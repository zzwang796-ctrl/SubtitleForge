"""
SubtitleForge - 视频翻译流水线
串联：音频提取 → 语音识别 → 语义断句 → SRT 生成
"""
import os
import sys
import json
import re
import subprocess
from pathlib import Path

# 添加模块路径
MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, MODULE_DIR)

from audio_extractor import AudioExtractor
from speech_recognizer import SpeechRecognizer


class SubtitlePipeline:
    """视频字幕生成流水线"""
    
    def __init__(self, ffmpeg_path=None, whisper_model="base", device="cpu"):
        self.ffmpeg_path = ffmpeg_path
        self.whisper_model = whisper_model
        self.device = device
        
        # 自动查找 ffmpeg
        self._ffmpeg = self._find_ffmpeg()
        
        # 模块
        self.extractor = None
        self.recognizer = None
    
    def _find_ffmpeg(self):
        """查找 ffmpeg"""
        if self.ffmpeg_path and os.path.exists(self.ffmpeg_path):
            return self.ffmpeg_path
        
        # 搜索项目目录下的 ffmpeg
        local_ffmpeg = os.path.join(MODULE_DIR, "ffmpeg", "ffmpeg.exe")
        if os.path.exists(local_ffmpeg):
            return local_ffmpeg
        
        # PATH 中查找
        try:
            result = subprocess.run(["where", "ffmpeg"], capture_output=True, text=True, shell=True)
            if result.returncode == 0:
                return result.stdout.strip().split('\n')[0]
        except:
            pass
        
        return "ffmpeg"  # 最后尝试直接使用命令
    
    # ========== 阶段 1: 音频提取 ==========
    
    def extract_audio(self, video_path, output_dir):
        """从视频提取音频"""
        os.makedirs(output_dir, exist_ok=True)
        
        extractor = AudioExtractor(self._ffmpeg)
        wav_path = extractor.extract_audio(
            video_path,
            output_dir=output_dir,
            sample_rate=16000,
            channels=1
        )
        
        return wav_path
    
    # ========== 阶段 2: 语音识别 ==========
    
    def recognize_speech(self, audio_path, output_dir, language=None):
        """语音转文字"""
        recognizer = SpeechRecognizer(
            model_size=self.whisper_model,
            device=self.device,
            compute_type="int8" if self.device == "cpu" else "float16"
        )
        
        result = recognizer.transcribe(audio_path, language=language, word_timestamps=True)
        
        # 保存原始识别结果
        json_path = os.path.join(output_dir, "raw_transcript.json")
        recognizer.save_result(result, json_path)
        
        return result
    
    # ========== 阶段 3: 语义断句 ==========
    
    def split_sentences(self, transcript, output_dir):
        """
        基于标点符号 + 停顿时长做语义断句
        规则：
        1. 优先按 .!?。！？ 等句末标点切分
        2. 无标点时，按停顿时长 >= 0.5s 切分
        3. 单句最长不超过 8 秒
        4. 合并过短的片段（< 0.5s）到相邻句子
        """
        segments = transcript.get("segments", [])
        if not segments:
            return []
        
        sentences = []
        current = {"start": None, "end": None, "text": "", "words": []}
        
        for seg in segments:
            text = seg["text"].strip()
            if not text:
                continue
            
            # 如果当前句为空，初始化
            if current["start"] is None:
                current["start"] = seg["start"]
            
            # 判断是否需要切句
            if current["text"]:
                gap = seg["start"] - current["end"]
                prev_ends_with_punct = current["text"].rstrip().endswith(('.', '!', '?', '。', '！', '？'))
                current_too_long = (seg["end"] - current["start"]) > 8.0
                
                if prev_ends_with_punct or gap > 0.5 or current_too_long:
                    # 保存当前句
                    sentences.append(current)
                    current = {"start": seg["start"], "end": None, "text": "", "words": []}
            
            # 追加到当前句
            current["text"] += " " + text if current["text"] else text
            current["end"] = seg["end"]
            current["words"].extend(seg.get("words", []))
        
        # 保存最后一句
        if current["text"]:
            sentences.append(current)
        
        # 合并过短句到前一句
        merged = []
        for s in sentences:
            duration = s["end"] - s["start"]
            if duration < 0.5 and merged:
                prev = merged[-1]
                prev["text"] += " " + s["text"]
                prev["end"] = s["end"]
                prev["words"].extend(s["words"])
            else:
                merged.append(s)
        
        # 保存断句结果
        split_path = os.path.join(output_dir, "sentences.json")
        with open(split_path, 'w', encoding='utf-8') as f:
            json.dump(merged, f, ensure_ascii=False, indent=2)
        
        print(f"断句完成: {len(segments)} 个原始片段 → {len(merged)} 个句子")
        
        return merged
    
    # ========== 阶段 4: SRT 生成 ==========
    
    def generate_srt(self, sentences, output_path, include_original=True, include_translation=None):
        """
        生成 SRT 字幕文件
        
        Args:
            sentences: 断句后的句子列表
            output_path: SRT 输出路径
            include_original: 是否包含原文
            include_translation: 译文列表（可选，与 sentences 一一对应）
        """
        lines = []
        
        for i, sent in enumerate(sentences):
            lines.append(str(i + 1))
            
            # 时间戳格式: HH:MM:SS,mmm
            start_ts = self._format_timestamp(sent["start"])
            end_ts = self._format_timestamp(sent["end"])
            lines.append(f"{start_ts} --> {end_ts}")
            
            # 字幕文本
            text = sent["text"].strip()
            if include_translation and i < len(include_translation):
                text += "\n" + include_translation[i]
            
            lines.append(text)
            lines.append("")  # 空行分隔
        
        srt_content = "\n".join(lines)
        
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(srt_content)
        
        print(f"SRT 已生成: {output_path} ({len(sentences)} 条字幕)")
        
        return output_path
    
    @staticmethod
    def _format_timestamp(seconds):
        """秒数 → SRT 时间戳"""
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    
    # ========== 一键执行 ==========
    
    def run(self, video_path, output_dir, source_lang=None):
        """
        一键执行完整流水线
        
        Returns:
            {
                "wav_path": "...",
                "transcript": {...},
                "sentences": [...],
                "srt_path": "..."
            }
        """
        os.makedirs(output_dir, exist_ok=True)
        
        print("=" * 60)
        print(f"开始处理视频: {video_path}")
        print("=" * 60)
        
        # Step 1: 提取音频
        print("\n[1/4] 提取音频...")
        wav_path = self.extract_audio(video_path, output_dir)
        
        # Step 2: 语音识别
        print("\n[2/4] 语音识别...")
        transcript = self.recognize_speech(wav_path, output_dir, language=source_lang)
        
        # Step 3: 语义断句
        print("\n[3/4] 语义断句...")
        sentences = self.split_sentences(transcript, output_dir)
        
        # Step 4: 生成 SRT
        print("\n[4/4] 生成 SRT 字幕...")
        srt_path = os.path.join(output_dir, "subtitle.srt")
        self.generate_srt(sentences, srt_path)
        
        print("\n" + "=" * 60)
        print("流水线执行完成！")
        print(f"  SRT 字幕: {srt_path}")
        print(f"  原始识别: {os.path.join(output_dir, 'raw_transcript.json')}")
        print(f"  断句结果: {os.path.join(output_dir, 'sentences.json')}")
        print("=" * 60)
        
        return {
            "wav_path": wav_path,
            "transcript": transcript,
            "sentences": sentences,
            "srt_path": srt_path
        }


def main():
    """测试流水线"""
    # 生成一个有语音的测试视频
    test_dir = os.path.join(MODULE_DIR, "test_pipeline")
    os.makedirs(test_dir, exist_ok=True)
    
    # 查找 ffmpeg
    ffmpeg = os.path.join(MODULE_DIR, "ffmpeg", "ffmpeg.exe")
    
    # 使用 ffmpeg 生成带人声的测试视频
    test_video = os.path.join(test_dir, "speech_test.mp4")
    
    if not os.path.exists(test_video):
        print("生成带人声的测试视频...")
        # 先用 PowerShell 的 TTS 生成语音，再合成视频
        # 这里简化：创建一个彩色测试图 + 静音的视频
        cmd = [
            ffmpeg,
            '-y',
            '-f', 'lavfi',
            '-i', 'color=c=0x1a1a2e:size=640x360:duration=5:rate=24',
            '-f', 'lavfi',
            '-i', 'anullsrc=r=16000:cl=mono',
            '-c:v', 'libx264',
            '-c:a', 'aac',
            '-shortest',
            test_video
        ]
        subprocess.run(cmd, capture_output=True)
        print(f"测试视频: {test_video}")
    
    # 运行流水线
    pipeline = SubtitlePipeline(whisper_model="base", device="cpu")
    result = pipeline.run(test_video, test_dir)
    
    # 打印 SRT 内容
    if os.path.exists(result["srt_path"]):
        print(f"\n生成的 SRT 内容:")
        with open(result["srt_path"], 'r', encoding='utf-8') as f:
            content = f.read()
            if content.strip():
                print(content[:500])
            else:
                print("(SRT 为空 - 测试视频无语音内容)")


if __name__ == "__main__":
    main()