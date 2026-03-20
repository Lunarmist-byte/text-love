import sys
import io
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QLineEdit, QFileDialog, QSlider, QColorDialog, 
    QGroupBox, QFormLayout, QSpacerItem, QSizePolicy, QProgressBar
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QPixmap, QImage, QColor, QFont, QCursor

from generator import generate_portrait

# -----------------
# STYLESHEET
# -----------------
DARK_THEME_QSS = """
QMainWindow {
    background-color: #1a1518;
}
QWidget {
    font-family: 'Segoe UI', 'Inter', sans-serif;
    color: #fdf2f8;
    font-size: 14px;
}
QGroupBox {
    border: 1px solid rgba(255, 175, 195, 0.15);
    border-radius: 10px;
    margin-top: 15px;
    background-color: rgba(35, 20, 25, 0.45);
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 5px;
    color: #fb7185;
    font-weight: bold;
}
QLabel {
    color: #e2e8f0;
}
QLineEdit {
    background-color: rgba(30, 15, 20, 0.6);
    border: 1px solid rgba(255, 175, 195, 0.15);
    border-radius: 8px;
    padding: 8px 12px;
    color: white;
}
QLineEdit:focus {
    border: 1px solid #f43f5e;
}
QPushButton {
    background-color: #3f1d24;
    border: 1px solid rgba(255, 175, 195, 0.15);
    border-radius: 8px;
    padding: 10px 16px;
    color: #fdf2f8;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #701a2e;
    border: 1px solid rgba(255, 175, 195, 0.3);
}
QPushButton:pressed {
    background-color: #2a1016;
}
QPushButton#GenerateBtn {
    background-color: #f43f5e;
    font-size: 16px;
    font-weight: bold;
    padding: 12px;
    margin-top: 10px;
    border: none;
}
QPushButton#GenerateBtn:hover {
    background-color: #e11d48;
}
QPushButton#GenerateBtn:disabled {
    background-color: #881337;
    color: #fbcfe8;
}
QSlider::groove:horizontal {
    border: 1px solid rgba(255, 175, 195, 0.15);
    height: 6px;
    background: rgba(30, 15, 20, 0.6);
    margin: 2px 0;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #f43f5e;
    border: 1px solid #e11d48;
    width: 16px;
    margin: -6px 0;
    border-radius: 8px;
}
QSlider::handle:horizontal:hover {
    background: #fb7185;
}
QProgressBar {
    border: 1px solid rgba(255, 175, 195, 0.15);
    border-radius: 8px;
    text-align: center;
    background-color: rgba(30, 15, 20, 0.6);
    color: transparent;
}
QProgressBar::chunk {
    background-color: #f43f5e;
    border-radius: 7px;
}
"""

# -----------------
# WORKER THREAD
# -----------------
class GenerationWorker(QThread):
    finished = pyqtSignal(bytes)
    error = pyqtSignal(str)

    def __init__(self, image_bytes, kwargs):
        super().__init__()
        self.image_bytes = image_bytes
        self.kwargs = kwargs

    def run(self):
        try:
            result_bytes = generate_portrait(self.image_bytes, **self.kwargs)
            self.finished.emit(result_bytes)
        except Exception as e:
            self.error.emit(str(e))

# -----------------
# MAIN WINDOW
# -----------------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Text-Love")
        self.resize(1100, 750)
        
        self.image_path = None
        self.font_path = None
        
        self.bg_color_hex = "#000000"
        self.text_color_hex = "#323232"
        
        self.result_bytes = None

        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(DARK_THEME_QSS)
        
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # LEFT PANEL (Controls)
        left_panel = QWidget()
        left_panel.setFixedWidth(380)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # Title
        title_label = QLabel("Text-Love")
        title_label.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #fb7185; margin-bottom: 15px;")
        left_layout.addWidget(title_label)
        
        # 1. Inputs Group
        input_group = QGroupBox("Content")
        input_form = QFormLayout(input_group)
        input_form.setSpacing(10)
        
        self.upload_img_btn = QPushButton("Browse Image...")
        self.upload_img_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.upload_img_btn.clicked.connect(self.select_image)
        self.img_label = QLabel("No image selected")
        self.img_label.setWordWrap(True)
        self.img_label.setStyleSheet("color: #94a3b8; font-size: 12px;")
        
        self.secret_msg_input = QLineEdit("I love you")
        self.secret_msg_input.setPlaceholderText("Background pattern text")
        
        self.caption_input = QLineEdit("always us")
        self.caption_input.setPlaceholderText("Polaroid caption text")
        
        input_form.addRow("Image:", self.upload_img_btn)
        input_form.addRow("", self.img_label)
        input_form.addRow("Message:", self.secret_msg_input)
        input_form.addRow("Caption:", self.caption_input)
        
        left_layout.addWidget(input_group)
        
        # 2. Appearance Group
        appear_group = QGroupBox("Appearance")
        appear_form = QFormLayout(appear_group)
        appear_form.setSpacing(10)
        
        # Font Upload
        self.font_btn = QPushButton("Select Custom Font (.ttf)")
        self.font_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.font_btn.clicked.connect(self.select_font)
        self.font_label = QLabel("Default font")
        self.font_label.setStyleSheet("color: #94a3b8; font-size: 12px;")
        
        appear_form.addRow("Font:", self.font_btn)
        appear_form.addRow("", self.font_label)
        
        # Sliders
        self.font_slider = QSlider(Qt.Orientation.Horizontal)
        self.font_slider.setRange(4, 30)
        self.font_slider.setValue(10)
        self.font_val_label = QLabel("10")
        self.font_slider.valueChanged.connect(lambda v: self.font_val_label.setText(str(v)))
        
        font_h = QHBoxLayout()
        font_h.addWidget(self.font_slider)
        font_h.addWidget(self.font_val_label)
        
        self.step_slider = QSlider(Qt.Orientation.Horizontal)
        self.step_slider.setRange(2, 25)
        self.step_slider.setValue(8)
        self.step_val_label = QLabel("8")
        self.step_slider.valueChanged.connect(lambda v: self.step_val_label.setText(str(v)))
        
        step_h = QHBoxLayout()
        step_h.addWidget(self.step_slider)
        step_h.addWidget(self.step_val_label)
        
        appear_form.addRow("Font Size:", font_h)
        appear_form.addRow("Step Size:", step_h)
        
        # Colors
        self.bg_color_btn = QPushButton("Pick Background Color")
        self.bg_color_btn.setStyleSheet("background-color: #000000; color: white; border: 1px solid #ffffff;")
        self.bg_color_btn.clicked.connect(self.select_bg_color)
        
        self.txt_color_btn = QPushButton("Pick Caption Color")
        self.txt_color_btn.setStyleSheet("background-color: #323232; color: white;")
        self.txt_color_btn.clicked.connect(self.select_text_color)
        
        appear_form.addRow("Bg Color:", self.bg_color_btn)
        appear_form.addRow("Text Color:", self.txt_color_btn)
        
        left_layout.addWidget(appear_group)
        
        # Spacer
        left_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        
        # Generate Button & Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0) # Indeterminate
        self.progress_bar.hide()
        left_layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel()
        self.status_label.setStyleSheet("color: #ef4444; font-weight: bold;")
        self.status_label.hide()
        left_layout.addWidget(self.status_label)
        
        self.generate_btn = QPushButton("Generate Portrait")
        self.generate_btn.setObjectName("GenerateBtn")
        self.generate_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.generate_btn.clicked.connect(self.generate_portrait_thread)
        left_layout.addWidget(self.generate_btn)
        
        # RIGHT PANEL (Preview)
        right_panel = QGroupBox("Result Preview")
        right_layout = QVBoxLayout(right_panel)
        
        self.preview_label = QLabel("Upload an image and hit Generate to see the magic.")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet("color: #cbd5e1; font-size: 16px; font-style: italic;")
        self.preview_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.preview_label.setMinimumSize(200, 200)
        right_layout.addWidget(self.preview_label)
        
        # Save Button
        self.save_btn = QPushButton("Save Artwork as...")
        self.save_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.save_btn.clicked.connect(self.save_image)
        self.save_btn.hide()
        right_layout.addWidget(self.save_btn)
        
        # Add to Main
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel, 1) # stretch 1 to fill space
        
    def select_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.jpeg)")
        if path:
            self.image_path = path
            self.img_label.setText(os.path.basename(path))
            
    def select_font(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Font", "", "Font Files (*.ttf *.otf)")
        if path:
            self.font_path = path
            self.font_label.setText(os.path.basename(path))

    def select_bg_color(self):
        color = QColorDialog.getColor(QColor(self.bg_color_hex), self, "Select Background Color")
        if color.isValid():
            self.bg_color_hex = color.name()
            # Dynamic text color for button
            text_c = "black" if color.lightness() > 128 else "white"
            self.bg_color_btn.setStyleSheet(f"background-color: {self.bg_color_hex}; color: {text_c};")
            
    def select_text_color(self):
        color = QColorDialog.getColor(QColor(self.text_color_hex), self, "Select Text Color")
        if color.isValid():
            self.text_color_hex = color.name()
            text_c = "black" if color.lightness() > 128 else "white"
            self.txt_color_btn.setStyleSheet(f"background-color: {self.text_color_hex}; color: {text_c};")

    def generate_portrait_thread(self):
        if not self.image_path:
            self.status_label.setText("Please select an image first.")
            self.status_label.show()
            return

        self.status_label.hide()
        self.generate_btn.setEnabled(False)
        self.generate_btn.setText("Generating... (Wait ~5-10s)")
        self.progress_bar.show()
        self.save_btn.hide()

        try:
            with open(self.image_path, "rb") as f:
                img_bytes = f.read()

            font_bytes = None
            if self.font_path:
                with open(self.font_path, "rb") as f:
                    font_bytes = f.read()

            kwargs = {
                "secret_message": self.secret_msg_input.text(),
                "final_caption": self.caption_input.text(),
                "font_bytes": font_bytes,
                "background_font_size": self.font_slider.value(),
                "step_size": self.step_slider.value(),
                "bg_color": self.bg_color_hex,
                "text_color": self.text_color_hex
            }

            self.worker = GenerationWorker(img_bytes, kwargs)
            self.worker.finished.connect(self.on_generation_success)
            self.worker.error.connect(self.on_generation_error)
            self.worker.start()

        except Exception as e:
            self.on_generation_error(str(e))

    def on_generation_success(self, result_bytes):
        self.result_bytes = result_bytes
        
        # Update Pixmap
        pixmap = QPixmap()
        pixmap.loadFromData(result_bytes)
        
        # Scale pixmap to fit label while maintaining aspect ratio
        scaled_pixmap = pixmap.scaled(
            self.preview_label.size(), 
            Qt.AspectRatioMode.KeepAspectRatio, 
            Qt.TransformationMode.SmoothTransformation
        )
        self.preview_label.setPixmap(scaled_pixmap)
        
        self.save_btn.show()
        self.reset_ui_state()

    def on_generation_error(self, error_msg):
        self.status_label.setText(f"Error: {error_msg}")
        self.status_label.show()
        self.reset_ui_state()

    def reset_ui_state(self):
        self.progress_bar.hide()
        self.generate_btn.setEnabled(True)
        self.generate_btn.setText("Generate Portrait")

    def save_image(self):
        if not self.result_bytes:
            return
            
        path, _ = QFileDialog.getSaveFileName(self, "Save Artwork", "portrait.png", "PNG Images (*.png);;JPEG Images (*.jpg)")
        if path:
            try:
                with open(path, "wb") as f:
                    f.write(self.result_bytes)
                self.status_label.setStyleSheet("color: #10b981; font-weight: bold;")
                self.status_label.setText(f"Saved successfully to {os.path.basename(path)}")
                self.status_label.show()
            except Exception as e:
                self.on_generation_error(str(e))
                
    # Handle resize events to keep the image appropriately scaled
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'result_bytes') and self.result_bytes:
            pixmap = QPixmap()
            pixmap.loadFromData(self.result_bytes)
            scaled_pixmap = pixmap.scaled(
                self.preview_label.size(), 
                Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation
            )
            self.preview_label.setPixmap(scaled_pixmap)


def main():
    app = QApplication(sys.argv)
    
    # Enable high DPI scaling
    app.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
