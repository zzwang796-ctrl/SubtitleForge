"""
SubtitleForge - 视频翻译字幕工具
"""
import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QCheckBox, QProgressBar,
    QListWidget, QListWidgetItem, QFrame, QFileDialog, QSplitter,
    QGroupBox, QLineEdit, QTextEdit, QScrollArea
)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QFont, QPalette, QColor, QLinearGradient, QIcon, QDragEnterEvent, QDropEvent


STYLE = """
QMainWindow {
    background-color: #18181f;
}
QLabel {
    color: #e0e0e0;
}
QComboBox {
    background: #14141c; border: 1px solid #2a2a40; border-radius: 6px;
    padding: 6px 10px; color: #c0c0d0; font-size: 12px; min-width: 100px;
}
QComboBox:hover { border-color: #5c5cfc; }
QComboBox::drop-down { border: none; width: 20px; }
QComboBox QAbstractItemView {
    background: #1a1a26; color: #c0c0d0; selection-background-color: #2a2a50;
    border: 1px solid #2a2a40;
}
QCheckBox {
    color: #9090a8; font-size: 12px; spacing: 6px;
}
QCheckBox::indicator {
    width: 16px; height: 16px; border-radius: 3px;
    border: 1px solid #3a3a55; background: #14141c;
}
QCheckBox::indicator:checked { background: #7c5cfc; border-color: #7c5cfc; }
QProgressBar {
    border: none; background: #25253a; border-radius: 3px; height: 5px;
    text-align: center; font-size: 10px; color: transparent;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7c5cfc, stop:1 #4da3ff);
    border-radius: 3px;
}
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical {
    width: 6px; background: #14141c; border-radius: 3px;
}
QScrollBar::handle:vertical {
    background: #2a2a40; border-radius: 3px; min-height: 30px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QGroupBox {
    color: #8a8a9a; font-size: 11px; font-weight: 600; border: 1px solid #25252f;
    border-radius: 8px; margin-top: 12px; padding-top: 16px;
}
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; }
QLineEdit {
    background: #14141c; border: 1px solid #2a2a40; border-radius: 5px;
    padding: 5px 8px; color: #c0c0d0; font-size: 11px;
}
QLineEdit:focus { border-color: #5c5cfc; }
"""


class DropZone(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.file_path = None
        self.setStyleSheet("""
            DropZone {
                border: 2px dashed #2a2a40; border-radius: 12px;
                background: #14141c; min-height: 200px;
            }
            DropZone:hover { border-color: #5c5cfc; background: #1a1a28; }
        """)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.icon_label = QLabel("🎥")
        self.icon_label.setFont(QFont("Segoe UI", 36))
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("color: #4a4a6a;")

        self.text_label = QLabel("拖拽视频文件到此处")
        self.text_label.setFont(QFont("Microsoft YaHei", 13))
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text_label.setStyleSheet("color: #6a6a80;")

        self.hint_label = QLabel("或点击选择文件 · 支持 MP4 / MKV / MOV / AVI")
        self.hint_label.setFont(QFont("Microsoft YaHei", 10))
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint_label.setStyleSheet("color: #48485a;")

        self.browse_btn = QPushButton("选择文件")
        self.browse_btn.setFont(QFont("Microsoft YaHei", 11))
        self.browse_btn.setFixedSize(120, 34)
        self.browse_btn.setStyleSheet("""
            QPushButton {
                background: transparent; border: 1px solid #3a3a55;
                border-radius: 7px; color: #9090a8;
            }
            QPushButton:hover { background: #1e1e2e; border-color: #5c5cfc; color: #c0c0d0; }
        """)
        self.browse_btn.clicked.connect(self._browse)

        layout.addWidget(self.icon_label)
        layout.addWidget(self.text_label)
        layout.addWidget(self.hint_label)
        layout.addSpacing(10)
        layout.addWidget(self.browse_btn, 0, Qt.AlignmentFlag.AlignCenter)

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "选择视频文件", "",
            "视频文件 (*.mp4 *.mkv *.mov *.avi *.webm *.flv);;所有文件 (*.*)"
        )
        if path:
            self.file_path = path
            self.text_label.setText(f"📁 {path.split('/')[-1].split(chr(92))[-1]}")
            self.text_label.setStyleSheet("color: #c0c0d0; font-weight: bold;")
            self.hint_label.setText(path)
            self.hint_label.setStyleSheet("color: #50506a; font-size: 9px;")

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("""
                DropZone { border: 2px dashed #7c5cfc; border-radius: 12px;
                background: #1a1a2a; min-height: 200px; }
            """)

    def dragLeaveEvent(self, event):
        self.setStyleSheet("""
            DropZone { border: 2px dashed #2a2a40; border-radius: 12px;
            background: #14141c; min-height: 200px; }
        """)

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            self.file_path = urls[0].toLocalFile()
            name = self.file_path.split('/')[-1].split(chr(92))[-1]
            self.text_label.setText(f"📁 {name}")
            self.text_label.setStyleSheet("color: #c0c0d0; font-weight: bold;")
            self.hint_label.setText(self.file_path)
            self.hint_label.setStyleSheet("color: #50506a; font-size: 9px;")
        self.dragLeaveEvent(None)


class SubtitleItem(QFrame):
    def __init__(self, start_time, end_time, original, translated, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            SubtitleItem {
                background: #14141c; border-radius: 8px; border-left: 3px solid #25253a;
                padding: 8px;
            }
            SubtitleItem:hover { border-left-color: #5c5cfc; background: #1a1a26; }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        time_lbl = QLabel(f"{start_time} → {end_time}")
        time_lbl.setStyleSheet("color: #50506a; font-size: 10px;")

        orig_lbl = QLabel(original)
        orig_lbl.setStyleSheet("color: #d0d0e0; font-size: 13px;")
        orig_lbl.setWordWrap(True)

        trans_lbl = QLabel(translated)
        trans_lbl.setStyleSheet("color: #7c5cfc; font-size: 12px;")
        trans_lbl.setWordWrap(True)

        layout.addWidget(time_lbl)
        layout.addWidget(orig_lbl)
        layout.addWidget(trans_lbl)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SubtitleForge - 视频翻译字幕工具")
        self.setMinimumSize(1100, 700)
        self.resize(1100, 720)
        self._init_ui()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # --- 左侧导航栏 ---
        sidebar = QWidget()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet("background: #141419; border-right: 1px solid #25252f;")
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(0, 20, 0, 12)
        side_layout.setSpacing(2)

        logo = QLabel("SubtitleForge")
        logo.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        logo.setStyleSheet(
            "color: #a78bfa; padding: 0 20px 24px 20px;"
            "background: transparent;"
        )
        side_layout.addWidget(logo)

        nav_items = [
            ("🎬", "翻译任务", True),
            ("📂", "历史记录", False),
            ("📋", "字幕编辑", False),
            ("🎙️", "配音管理", False),
            ("⚙️", "设置", False),
        ]
        for icon, name, active in nav_items:
            btn = QPushButton(f"  {icon}  {name}")
            btn.setFont(QFont("Microsoft YaHei", 11))
            btn.setFixedHeight(38)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            if active:
                btn.setStyleSheet("""
                    QPushButton {
                        background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                            stop:0 rgba(124,92,252,30), stop:1 rgba(77,163,255,18));
                        color: #a78bfa; font-weight: bold; text-align: left;
                        border: none; border-radius: 8px; margin: 2px 10px;
                        padding-left: 6px;
                    }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background: transparent; color: #8a8a9a; text-align: left;
                        border: none; border-radius: 8px; margin: 2px 10px;
                        padding-left: 6px;
                    }
                    QPushButton:hover { background: #1e1e2a; color: #c0c0d0; }
                """)
            side_layout.addWidget(btn)

        side_layout.addStretch()
        ver = QLabel("v1.0.0-alpha")
        ver.setStyleSheet("color: #48485a; font-size: 10px; padding: 0 20px;")
        side_layout.addWidget(ver)
        root.addWidget(sidebar)

        # --- 中央主区域 ---
        main_area = QVBoxLayout()
        main_area.setContentsMargins(0, 0, 0, 0)
        main_area.setSpacing(0)

        # 顶部工具栏
        toolbar = QWidget()
        toolbar.setFixedHeight(52)
        toolbar.setStyleSheet("background: #18181f; border-bottom: 1px solid #25252f;")
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(20, 8, 20, 8)

        title_lbl = QLabel("新建翻译任务")
        title_lbl.setFont(QFont("Microsoft YaHei", 13, QFont.Weight.Bold))
        title_lbl.setStyleSheet("color: #e0e0e0;")

        batch_btn = QPushButton("批量导入")
        batch_btn.setFont(QFont("Microsoft YaHei", 10))
        batch_btn.setFixedHeight(30)
        batch_btn.setStyleSheet("""
            QPushButton {
                background: transparent; border: 1px solid #30304a;
                border-radius: 6px; color: #a0a0b8; padding: 0 14px;
            }
            QPushButton:hover { background: #20202d; }
        """)

        start_btn = QPushButton("开始翻译")
        start_btn.setFont(QFont("Microsoft YaHei", 10, QFont.Weight.Bold))
        start_btn.setFixedHeight(30)
        start_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #7c5cfc, stop:1 #4da3ff);
                color: #fff; border: none; border-radius: 6px; padding: 0 18px;
            }
            QPushButton:hover { opacity: 0.88; }
        """)

        tb_layout.addWidget(title_lbl)
        for tag_text in ["MP4", "MKV", "MOV", "AVI"]:
            tag = QLabel(tag_text)
            tag.setStyleSheet("""
                color: #8a8aaa; font-size: 10px; background: #25253a;
                border-radius: 8px; padding: 2px 8px;
            """)
            tb_layout.addWidget(tag)
        tb_layout.addStretch()
        tb_layout.addWidget(batch_btn)
        tb_layout.addWidget(start_btn)
        main_area.addWidget(toolbar)

        # --- 内容区 ---
        content = QHBoxLayout()
        content.setContentsMargins(20, 16, 20, 16)
        content.setSpacing(16)

        # 左侧：视频面板
        left_panel = QVBoxLayout()
        left_panel.setSpacing(10)

        self.drop_zone = DropZone()
        left_panel.addWidget(self.drop_zone)

        # 语言设置
        lang_widget = QWidget()
        lang_layout = QHBoxLayout(lang_widget)
        lang_layout.setContentsMargins(0, 0, 0, 0)
        lang_layout.setSpacing(8)

        src_label = QLabel("源语言")
        src_label.setStyleSheet("color: #7a7a90; font-size: 11px;")
        self.src_combo = QComboBox()
        self.src_combo.addItems(["自动检测", "英语", "日语", "韩语", "中文", "法语", "德语"])

        tgt_label = QLabel("目标")
        tgt_label.setStyleSheet("color: #7a7a90; font-size: 11px;")
        self.tgt_combo = QComboBox()
        self.tgt_combo.addItems(["中文（简体）", "英语", "日语", "韩语", "法语", "德语"])
        self.tgt_combo.setCurrentIndex(0)

        lang_layout.addWidget(src_label)
        lang_layout.addWidget(self.src_combo)
        lang_layout.addWidget(tgt_label)
        lang_layout.addWidget(self.tgt_combo)
        lang_layout.addStretch()
        left_panel.addWidget(lang_widget)

        # 选项勾选
        opt_layout = QHBoxLayout()
        opt_layout.setSpacing(16)
        self.chk_bilingual = QCheckBox("双语字幕")
        self.chk_bilingual.setChecked(True)
        self.chk_voice = QCheckBox("生成配音")
        self.chk_burn = QCheckBox("硬字幕烧录")
        opt_layout.addWidget(self.chk_bilingual)
        opt_layout.addWidget(self.chk_voice)
        opt_layout.addWidget(self.chk_burn)
        opt_layout.addStretch()
        left_panel.addLayout(opt_layout)

        left_container = QWidget()
        left_container.setLayout(left_panel)
        left_container.setFixedWidth(480)
        content.addWidget(left_container)

        # 右侧：字幕预览
        right_panel = QVBoxLayout()
        right_panel.setSpacing(8)

        preview_header = QHBoxLayout()
        header_lbl = QLabel("字幕预览")
        header_lbl.setFont(QFont("Microsoft YaHei", 11, QFont.Weight.Bold))
        header_lbl.setStyleSheet("color: #9090a8;")

        badge1 = QLabel("EN → ZH")
        badge1.setStyleSheet("color: #7c5cfc; font-size: 10px; background: #1e1e32; border-radius: 8px; padding: 2px 8px;")
        badge2 = QLabel("DeepSeek")
        badge2.setStyleSheet("color: #4da3ff; font-size: 10px; background: #1a1a30; border-radius: 8px; padding: 2px 8px;")

        preview_header.addWidget(header_lbl)
        preview_header.addWidget(badge1)
        preview_header.addWidget(badge2)
        preview_header.addStretch()
        right_panel.addLayout(preview_header)

        # 字幕列表区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        sub_container = QWidget()
        sub_layout = QVBoxLayout(sub_container)
        sub_layout.setContentsMargins(0, 0, 4, 0)
        sub_layout.setSpacing(6)

        demos = [
            ("00:00:01", "00:00:03", "We're standing at a pivotal moment in history.", "我们正站在历史的关键时刻。"),
            ("00:00:04", "00:00:07", "Technology is reshaping every aspect of our lives.", "技术正在重塑我们生活的方方面面。"),
            ("00:00:08", "00:00:11", "And the pace of change is only accelerating.", "而变革的步伐只会越来越快。"),
            ("00:00:12", "00:00:15", "The question is — are we ready for what's coming?", "问题是——我们准备好迎接即将到来的一切了吗？"),
            ("00:00:16", "00:00:19", "Innovation doesn't wait for permission.", "创新不会等待许可。"),
            ("00:00:20", "00:00:23", "It rewards those who dare to act first.", "它奖励那些敢于先行的人。"),
        ]
        for start, end, orig, trans in demos:
            sub_layout.addWidget(SubtitleItem(start, end, orig, trans))

        sub_layout.addStretch()
        scroll.setWidget(sub_container)
        right_panel.addWidget(scroll)

        right_container = QWidget()
        right_container.setLayout(right_panel)
        content.addWidget(right_container, 1)

        main_area.addLayout(content)

        # 底部状态栏
        statusbar = QWidget()
        statusbar.setFixedHeight(40)
        statusbar.setStyleSheet("background: #18181f; border-top: 1px solid #25252f;")
        sb_layout = QHBoxLayout(statusbar)
        sb_layout.setContentsMargins(20, 0, 20, 0)

        dot = QLabel("●")
        dot.setStyleSheet("color: #4da3ff; font-size: 8px;")
        ready_lbl = QLabel("就绪")
        ready_lbl.setStyleSheet("color: #5a5a78; font-size: 11px;")

        progress = QProgressBar()
        progress.setValue(0)
        progress.setFixedHeight(4)
        progress.setTextVisible(False)

        pct_lbl = QLabel("0%")
        pct_lbl.setStyleSheet("color: #5a5a78; font-size: 11px;")

        sb_layout.addWidget(dot)
        sb_layout.addWidget(ready_lbl)
        sb_layout.addStretch()
        sb_layout.addWidget(QLabel("进度"))
        sb_layout.addWidget(progress, 1)
        sb_layout.addWidget(pct_lbl)

        main_area.addWidget(statusbar)
        main_area.addWidget(QLabel(""))  # spacer

        main_container = QWidget()
        main_container.setLayout(main_area)
        root.addWidget(main_container, 1)

        # --- 右侧属性面板 ---
        props = QWidget()
        props.setFixedWidth(240)
        props.setStyleSheet("background: #141419; border-left: 1px solid #25252f;")
        prop_layout = QVBoxLayout(props)
        prop_layout.setContentsMargins(16, 16, 16, 16)
        prop_layout.setSpacing(16)

        # 翻译引擎
        eng_group = QGroupBox("翻译引擎")
        eng_layout = QVBoxLayout(eng_group)
        eng_layout.setSpacing(8)

        eng_combo = QComboBox()
        eng_combo.addItems(["DeepSeek V3", "GPT-4o", "本地 Qwen2.5"])
        api_row = QHBoxLayout()
        api_row.addWidget(QLabel("API Key"))
        api_input = QLineEdit()
        api_input.setEchoMode(QLineEdit.EchoMode.Password)
        api_input.setText("sk-xxxxxxxxxxxx")
        api_row.addWidget(api_input)

        model_row = QHBoxLayout()
        model_row.addWidget(QLabel("模型"))
        model_row.addWidget(QLabel("deepseek-chat"))

        eng_layout.addWidget(eng_combo)
        eng_layout.addLayout(api_row)
        eng_layout.addLayout(model_row)
        prop_layout.addWidget(eng_group)

        # 识别模型
        asr_group = QGroupBox("识别模型")
        asr_layout = QVBoxLayout(asr_group)
        asr_layout.setSpacing(8)

        asr_combo = QComboBox()
        asr_combo.addItems(["faster-whisper", "FunASR", "WhisperX"])

        size_row = QHBoxLayout()
        size_row.addWidget(QLabel("模型大小"))
        size_combo = QComboBox()
        size_combo.addItems(["large-v3", "medium", "small"])
        size_row.addWidget(size_combo)

        dev_row = QHBoxLayout()
        dev_row.addWidget(QLabel("设备"))
        dev_combo = QComboBox()
        dev_combo.addItems(["GPU (CUDA)", "CPU"])
        dev_row.addWidget(dev_combo)

        asr_layout.addWidget(asr_combo)
        asr_layout.addLayout(size_row)
        asr_layout.addLayout(dev_row)
        prop_layout.addWidget(asr_group)

        # 字幕样式
        style_group = QGroupBox("字幕样式")
        sty_layout = QVBoxLayout(style_group)
        sty_layout.setSpacing(6)

        font_row = QHBoxLayout()
        font_combo = QComboBox()
        font_combo.addItems(["微软雅黑", "思源黑体", "苹方"])
        font_size = QLineEdit("18")
        font_size.setFixedWidth(44)
        font_row.addWidget(font_combo)
        font_row.addWidget(QLabel("大小"))
        font_row.addWidget(font_size)

        color_row = QHBoxLayout()
        color_row.addWidget(QLabel("原文 ■"))
        color_row.addWidget(QLabel("译文 ■"))
        color_row.itemAt(0).widget().setStyleSheet("color: #fff;")
        color_row.itemAt(1).widget().setStyleSheet("color: #7c5cfc;")

        pos_combo = QComboBox()
        pos_combo.addItems(["底部居中", "底部偏左"])

        sty_layout.addLayout(font_row)
        sty_layout.addLayout(color_row)
        sty_layout.addWidget(pos_combo)
        prop_layout.addWidget(style_group)

        # 输出设置
        out_group = QGroupBox("输出设置")
        out_layout = QVBoxLayout(out_group)
        out_layout.setSpacing(6)

        fmt_combo = QComboBox()
        fmt_combo.addItems(["H.264 MP4", "H.265 MP4", "仅导出 SRT"])

        out_dir = QLineEdit("Videos/Translated")

        out_layout.addWidget(fmt_combo)
        out_layout.addWidget(out_dir)
        prop_layout.addWidget(out_group)

        prop_layout.addStretch()
        root.addWidget(props)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()