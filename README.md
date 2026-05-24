# SubtitleForge

视频翻译字幕工具 —— 自动提取音频、语音识别、生成双语字幕，一站式视频字幕制作流水线。

## 项目简介

SubtitleForge 是一个基于 Python 的桌面视频字幕生成与翻译工具，支持从视频中自动提取音频、使用 Whisper 模型进行语音识别、语义断句并生成 SRT 字幕文件，后续可接入 LLM 进行字幕翻译并嵌入原视频。

### 核心功能（Phase 1 已完成）

| 模块 | 功能 | 状态 |
|------|------|------|
| 音频提取 | 从视频文件中提取高质量 WAV 音频（16kHz/单声道） | 已完成 |
| 语音识别 | faster-whisper 引擎，支持 tiny~large-v3 多模型 | 已完成 |
| 语义断句 | 基于标点+时长阈值的智能断句 | 已完成 |
| SRT生成 | 自动生成标准 SRT 格式字幕文件 | 已完成 |
| 一键流水线 | `SubtitlePipeline.run(video_path, output_dir)` 全自动化 | 已完成 |
| PyQt6 GUI | 现代化暗色 UI 界面（拖拽导入、实时预览） | UI原型已完成 |

### 计划中的功能

- **LLM 翻译**（Phase 1 剩余）：接入 OpenAI/本地 LLM API 实现字幕翻译
- **软字幕嵌入**（Phase 1 剩余）：将 SRT 字幕嵌入原视频
- **UI 接线**（Phase 1 剩余）：GUI 与后端流水线打通
- **质量提升**（Phase 2）：VAD 静音检测、格式兼容性优化
- **完整体验**（Phase 3）：批量处理、字幕编辑器、导出配置
- **高级特性**（Phase 4）：说话人分离、插件系统、云服务

## 项目结构

```
SubtitleForge/
├── subtitleforge.py      # PyQt6 GUI 界面
├── audio_extractor.py    # 音频提取模块（依赖 ffmpeg）
├── speech_recognizer.py  # 语音识别模块（faster-whisper）
├── pipeline.py           # 流水线编排（一键运行）
├── ffmpeg/               # ffmpeg 便携版
│   ├── ffmpeg.exe
│   └── ffprobe.exe
├── requirements.txt
├── .gitignore
└── README.md
```

## 快速开始

### 环境要求

- Python 3.10+
- Windows 10/11（暂仅支持 Windows）
- 至少 2GB 可用内存（base 模型）

### 安装

```bash
git clone https://github.com/yourusername/SubtitleForge.git
cd SubtitleForge
pip install -r requirements.txt
```

ffmpeg 已包含在 `ffmpeg/` 目录下，无需额外安装。

### 使用

**命令行：**

```python
from pipeline import SubtitlePipeline

pipeline = SubtitlePipeline(whisper_model="base", device="cpu")
pipeline.run("your_video.mp4", output_dir="./output")
```

**GUI 界面：**

```bash
python subtitleforge.py
```

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| GUI | PyQt6 | 桌面界面框架 |
| AI引擎 | faster-whisper | 语音识别（CTranslate2加速） |
| 音频处理 | ffmpeg + pydub | 音频提取与格式转换 |
| 翻译 | OpenAI API / 本地 LLM | 计划中 |
| 打包 | PyInstaller | Windows EXE 分发 |

## Whisper 模型选择

| 模型 | 内存 | 速度 | 准确率 | 推荐场景 |
|------|------|------|--------|----------|
| tiny | ~1GB | 最快 | 低 | 快速测试 |
| base | ~1GB | 快 | 中 | 日常使用 |
| small | ~2GB | 中 | 中高 | 常规制作 |
| medium | ~5GB | 慢 | 高 | 高质量 |
| large-v3 | ~10GB | 最慢 | 最高 | 专业制作 |

首次使用时会自动从 HuggingFace 下载模型。

## 开发路线图

### Phase 1：核心闭环（6.5天）—— 进行中
- [x] 音频提取
- [x] 语音识别（Whisper base）
- [x] 语义断句 + SRT 生成
- [ ] LLM 翻译
- [ ] 软字幕嵌入
- [ ] GUI 接线

### Phase 2：质量提升（5.5天）
- [ ] VAD 静音检测
- [ ] 多格式视频支持
- [ ] 断句参数可调
- [ ] 错误处理完善
- [ ] 性能优化

### Phase 3：完整体验（9.5天）
- [ ] 批量处理
- [ ] 字幕编辑器
- [ ] 翻译记忆库
- [ ] 样式模板
- [ ] 导出配置持久化

### Phase 4：高级特性（9天）
- [ ] 说话人分离
- [ ] 插件系统
- [ ] 云服务集成

## 许可证

MIT License
