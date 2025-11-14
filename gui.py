from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QSpinBox,
                             QFileDialog, QProgressBar, QMessageBox, QGroupBox,
                             QFormLayout, QSplitter, QScrollArea)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QPixmap, QImage
import sys
import os
from image_processor import ImageProcessor
from pattern_generator import PatternGenerator


class ProcessingThread(QThread):
    progress = pyqtSignal(int)
    finished_processing = pyqtSignal(object, object, object)
    error = pyqtSignal(str)

    def __init__(self, image_path, max_colors, max_size):
        super().__init__()
        self.image_path = image_path
        self.max_colors = max_colors
        self.max_size = max_size

    def run(self):
        try:
            processor = ImageProcessor()
            pattern, color_mapping, dimensions = processor.process_image(
                self.image_path, self.max_colors, self.max_size
            )
            self.finished_processing.emit(pattern, color_mapping, dimensions)
        except Exception as e:
            self.error.emit(str(e))


class CrossStitchGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.current_pattern = None
        self.color_mapping = None

    def init_ui(self):
        self.setWindowTitle("Cross Stitch Pattern Generator")
        self.setGeometry(100, 100, 1200, 800)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QHBoxLayout(central_widget)

        left_panel = QWidget()
        left_panel.setMaximumWidth(300)
        left_layout = QVBoxLayout(left_panel)

        settings_group = QGroupBox("Настройки схемы")
        settings_layout = QFormLayout(settings_group)

        self.max_colors_spin = QSpinBox()
        self.max_colors_spin.setRange(2, 50)
        self.max_colors_spin.setValue(15)

        self.max_size_spin = QSpinBox()
        self.max_size_spin.setRange(50, 500)
        self.max_size_spin.setValue(200)

        settings_layout.addRow("Макс. цветов:", self.max_colors_spin)
        settings_layout.addRow("Макс. размер:", self.max_size_spin)

        self.load_btn = QPushButton("Загрузить изображение")
        self.generate_btn = QPushButton("Создать схему")
        self.save_btn = QPushButton("Сохранить схему")

        self.load_btn.clicked.connect(self.load_image)
        self.generate_btn.clicked.connect(self.generate_pattern)
        self.save_btn.clicked.connect(self.save_pattern)

        self.generate_btn.setEnabled(False)
        self.save_btn.setEnabled(False)

        # Прогресс бар
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

        self.info_label = QLabel("Загрузите изображение для начала")
        self.info_label.setWordWrap(True)

        left_layout.addWidget(settings_group)
        left_layout.addWidget(self.load_btn)
        left_layout.addWidget(self.generate_btn)
        left_layout.addWidget(self.save_btn)
        left_layout.addWidget(self.progress_bar)
        left_layout.addWidget(self.info_label)
        left_layout.addStretch()

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        self.preview_label = QLabel("Предпросмотр схемы")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(600, 400)
        self.preview_label.setStyleSheet("border: 1px solid gray;")

        right_layout.addWidget(QLabel("Предпросмотр:"))
        right_layout.addWidget(self.preview_label)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 900])

        layout.addWidget(splitter)

    def load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите изображение", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )

        if file_path:
            self.image_path = file_path
            self.generate_btn.setEnabled(True)
            self.info_label.setText(f"Загружено: {os.path.basename(file_path)}")

            pixmap = QPixmap(file_path)
            scaled_pixmap = pixmap.scaled(400, 400, Qt.AspectRatioMode.KeepAspectRatio)
            self.preview_label.setPixmap(scaled_pixmap)

    def generate_pattern(self):
        if not hasattr(self, 'image_path'):
            QMessageBox.warning(self, "Ошибка", "Сначала загрузите изображение!")
            return

        self.progress_bar.setVisible(True)
        self.generate_btn.setEnabled(False)

        max_colors = self.max_colors_spin.value()
        max_size = self.max_size_spin.value()

        self.thread = ProcessingThread(self.image_path, max_colors, max_size)
        self.thread.finished_processing.connect(self.on_processing_finished)
        self.thread.error.connect(self.on_processing_error)
        self.thread.start()

    def on_processing_finished(self, pattern, color_mapping, dimensions):
        self.current_pattern = pattern
        self.color_mapping = color_mapping

        self.progress_bar.setVisible(False)
        self.generate_btn.setEnabled(True)
        self.save_btn.setEnabled(True)

        generator = PatternGenerator()
        preview_path = "preview_temp.png"
        generator.create_preview_image(pattern, color_mapping, preview_path)

        pixmap = QPixmap(preview_path)
        self.preview_label.setPixmap(pixmap)

        width, height = dimensions
        self.info_label.setText(
            f"Схема создана!\n"
            f"Размер: {width} × {height} крестиков\n"
            f"Использовано цветов: {len(color_mapping)}"
        )

    def on_processing_error(self, error_msg):
        self.progress_bar.setVisible(False)
        self.generate_btn.setEnabled(True)
        QMessageBox.critical(self, "Ошибка обработки", f"Произошла ошибка:\n{error_msg}")

    def save_pattern(self):
        if self.current_pattern is None or self.color_mapping is None:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить схему", "",
            "SVG files (*.svg);;PNG files (*.png)"
        )

        if file_path:
            generator = PatternGenerator()

            if file_path.endswith('.svg'):
                generator.create_svg_pattern(self.current_pattern, self.color_mapping, file_path)
            else:
                generator.create_preview_image(self.current_pattern, self.color_mapping, file_path)

            QMessageBox.information(self, "Успех", f"Схема сохранена в:\n{file_path}")