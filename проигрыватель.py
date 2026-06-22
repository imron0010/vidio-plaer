import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QPushButton, QVBoxLayout,
                             QHBoxLayout, QWidget, QFileDialog, QLabel, QSlider,
                             QGroupBox, QComboBox, QScrollArea, QDialog, QFormLayout, QListWidget, QTabWidget,
                             QListWidgetItem)
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget
from PyQt6.QtCore import QUrl, Qt
from pymediainfo import MediaInfo


class SettingsDialog(QDialog):
    def __init__(self, parent, track_combo, video_combo):
        super().__init__(parent)
        self.setWindowTitle("Настройки")
        layout = QFormLayout()
        layout.addRow("Аудио:", track_combo)
        layout.addRow("Качество:", video_combo)
        layout.addRow(QPushButton("Закрыть", clicked=self.close))
        self.setLayout(layout)


class VideoPlayer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pro Video Player")
        self.resize(1200, 800)

        self.media_player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.media_player.setAudioOutput(self.audio_output)

        self.video_widget = QVideoWidget()
        self.scroll = QScrollArea()
        self.scroll.setWidget(self.video_widget)
        self.scroll.setWidgetResizable(True)
        self.media_player.setVideoOutput(self.video_widget)

        self.track_combo = QComboBox()
        self.video_combo = QComboBox()
        self.recent_list = QListWidget()

        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout()
        left_layout = QVBoxLayout()

        # Верхняя панель (Зум + Шестеренка)
        top_bar = QHBoxLayout()
        btn_in = QPushButton("+");
        btn_out = QPushButton("-")
        btn_in.setFixedSize(40, 40);
        btn_out.setFixedSize(40, 40)
        btn_in.clicked.connect(lambda: self.change_zoom(0.2))
        btn_out.clicked.connect(lambda: self.change_zoom(-0.2))
        set_btn = QPushButton("⚙️");
        set_btn.setFixedSize(40, 40)
        set_btn.clicked.connect(lambda: SettingsDialog(self, self.track_combo, self.video_combo).exec())
        top_bar.addStretch();
        top_bar.addWidget(btn_out);
        top_bar.addWidget(btn_in);
        top_bar.addWidget(set_btn)

        left_layout.addLayout(top_bar)
        left_layout.addWidget(self.scroll)

        # Перемотка
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.sliderMoved.connect(lambda pos: self.media_player.setPosition(pos))
        left_layout.addWidget(QLabel("Перемотка:"));
        left_layout.addWidget(self.slider)

        # Скорость
        speed_group = QGroupBox("Скорость")
        speed_layout = QVBoxLayout()
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(5, 20);
        self.speed_slider.setValue(10)
        self.speed_slider.valueChanged.connect(lambda v: self.media_player.setPlaybackRate(v / 10.0))
        speed_layout.addWidget(self.speed_slider);
        speed_group.setLayout(speed_layout)
        left_layout.addWidget(speed_group)

        # Кнопки
        btn_layout = QHBoxLayout()
        self.btn_play = QPushButton("Play");
        self.btn_play.clicked.connect(self.media_player.play)
        self.btn_pause = QPushButton("Pause");
        self.btn_pause.clicked.connect(self.media_player.pause)
        self.btn_open = QPushButton("Открыть");
        self.btn_open.clicked.connect(self.open_file)
        btn_layout.addWidget(self.btn_play);
        btn_layout.addWidget(self.btn_pause);
        btn_layout.addWidget(self.btn_open)
        left_layout.addLayout(btn_layout)

        # Правая панель (Недавние)
        self.tabs = QTabWidget()
        self.tabs.addTab(self.recent_list, "Недавние")

        main_layout.addLayout(left_layout, 3);
        main_layout.addWidget(self.tabs, 1)
        container = QWidget();
        container.setLayout(main_layout);
        self.setCentralWidget(container)

        self.media_player.positionChanged.connect(lambda pos: self.slider.setValue(pos))
        self.media_player.durationChanged.connect(lambda dur: self.slider.setRange(0, dur))

    def change_zoom(self, delta):
        self.video_widget.setFixedSize(self.video_widget.sizeHint() * (1.0 + delta))

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выберите видео")
        if path:
            self.media_player.setSource(QUrl.fromLocalFile(path))
            self.media_player.play()
            self.recent_list.addItem(os.path.basename(path))
            mi = MediaInfo.parse(path)
            self.track_combo.clear()
            self.video_combo.clear()
            for t in mi.tracks:
                if t.track_type == 'Audio':
                    self.track_combo.addItem(f"{t.language or 'Аудио'} ({t.format})")
                elif t.track_type == 'Video':
                    self.video_combo.addItem(f"{t.width}x{t.height}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VideoPlayer()
    window.show()
    sys.exit(app.exec())