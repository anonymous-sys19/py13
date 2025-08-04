# metadatos_widget_exiftool.py

import sys
import os
import subprocess
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QFileDialog,
    QTextEdit
)
from PyQt5.QtGui import QFont, QPalette, QColor
from PyQt5.QtCore import Qt


class MetadataWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🕵️‍♂️ Inspector de Metadatos (ExifTool) - Kali Style")
        self.setFixedSize(700, 500)
        self.setAcceptDrops(True)
        self.init_ui()
        self.set_dark_mode()

    def set_dark_mode(self):
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor("#1e1e1e"))
        palette.setColor(QPalette.WindowText, Qt.white)
        palette.setColor(QPalette.Base, QColor("#121212"))
        palette.setColor(QPalette.Text, Qt.green)
        palette.setColor(QPalette.Button, QColor("#333"))
        palette.setColor(QPalette.ButtonText, Qt.white)
        self.setPalette(palette)

    def init_ui(self):
        layout = QVBoxLayout()

        self.label = QLabel("📂 Arrastra una imagen aquí o pulsa el botón para seleccionar")
        self.label.setFont(QFont("Consolas", 12))
        self.label.setAlignment(Qt.AlignCenter)

        self.btn = QPushButton("Seleccionar Imagen")
        self.btn.clicked.connect(self.load_image)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Courier", 10))

        layout.addWidget(self.label)
        layout.addWidget(self.btn)
        layout.addWidget(self.output)

        self.setLayout(layout)

    def load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Selecciona una imagen", "", "Imágenes (*.jpg *.jpeg *.png *.webp *.heic)")
        if file_path:
            self.analyze_image(file_path)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.heic')):
                self.analyze_image(file_path)

    def analyze_image(self, path):
        self.output.clear()
        filename = os.path.basename(path)
        self.label.setText(f"📄 Analizando: {filename}")

        is_whatsapp = "WA" in filename.upper() or "whatsapp" in path.lower()

        try:
            result = subprocess.run(["exiftool", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            if result.returncode != 0 or not result.stdout.strip():
                self.output.append("⚠️ No se encontraron metadatos o hubo un error al procesar.")
                if is_whatsapp:
                    self.output.append("📱 Parece que esta imagen fue enviada por WhatsApp y los metadatos fueron eliminados.")
            else:
                self.output.setPlainText(result.stdout)
                if is_whatsapp:
                    self.output.append("\n📱 Advertencia: El nombre del archivo sugiere que fue enviado por WhatsApp.")
        except Exception as e:
            self.output.append(f"❌ Error al ejecutar exiftool: {e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = MetadataWidget()
    widget.show()
    sys.exit(app.exec_())
