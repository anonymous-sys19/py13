import sys
import subprocess
import re
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton,
    QLineEdit, QFileDialog, QProgressBar, QCheckBox, QTextEdit
)
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton,
    QLineEdit, QFileDialog, QProgressBar, QCheckBox, QTextEdit, QHBoxLayout
)
from PyQt5.QtCore import QThread, pyqtSignal
import os

 
home_directory = os.path.expanduser("~")
# Ruta al archivo historial.txt en el directorio .yutu
historial_path = os.path.join(home_directory, ".yutu", "historial.txt")

CONFIG_FILE = os.path.join(home_directory, ".yutu", "config.txt")



class YTDLPWorker(QThread):
    progress = pyqtSignal(int)
    info = pyqtSignal(str)
    done = pyqtSignal(str)
    status = pyqtSignal(str)

    def __init__(self, url_or_file, mp3_mode, is_list, download_path):
        super().__init__()
        self.url_or_file = url_or_file
        self.mp3_mode = mp3_mode
        self.is_list = is_list
        self.download_path = download_path

    def run(self):
        output_template = os.path.join(self.download_path, "%(title)s.%(ext)s")
        command = [
            "yt-dlp",
            "-x", "--audio-format", "mp3", "--audio-quality", "0"
        ] if self.mp3_mode else [
            "yt-dlp", "-f", "136+140"
        ]
        command += ["-o", output_template]
        command += ["-i"]  # Ignorar errores

        if self.is_list:
            command += ["-a", self.url_or_file]
        else:
            command += [self.url_or_file]

        process = subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1
        )

        for line in process.stdout:
            self.info.emit(line.strip())
            self.extract_progress(line.strip())

        process.wait()
        self.done.emit("✅ Descarga finalizada")
        self.guardar_historial()

    def extract_progress(self, text):
        # Acepta 100% y decimales también
        match = re.search(r'\[download\]\s+(\d+(?:\.\d+)?)% of ([\d\.]+\w+) at ([\d\.]+\w+/s) ETA ([\d:]+)', text)
        if match:
            percent = float(match.group(1))
            size = match.group(2)
            speed = match.group(3)
            eta = match.group(4)
            self.status.emit(f"📦 {size} | ⚡ {speed} | ⏳ {eta}")
            self.progress.emit(int(percent))

    def guardar_historial(self):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        tipo = "MP3" if self.mp3_mode else "Video 720p"
        modo = "Lista" if self.is_list else "URL"
        entrada = self.url_or_file
        with open(historial_path, "a", encoding="utf-8") as f:
            f.write(f"[{now}] Tipo: {tipo} | Modo: {modo} | Entrada: {entrada}\n")


class YTDLPDownloader(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Descargador YouTube GUI - yt-dlp")
        self.setStyleSheet(""" /* ESTILO ORIGINAL */ """)
        self.download_path = self.load_config_path()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        path_layout = QHBoxLayout()
        self.btn_settings = QPushButton("⚙️ Ajustes")
        self.btn_settings.clicked.connect(self.set_download_path)
        path_layout.addWidget(QLabel("Ruta de descarga:"))
        self.path_display = QLabel(self.download_path or "📁 Carpeta actual")
        path_layout.addWidget(self.path_display)
        path_layout.addWidget(self.btn_settings)
        layout.addLayout(path_layout)

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("URL del video o archivo .txt")
        layout.addWidget(self.url_input)

        self.btn_browse = QPushButton("📂 Seleccionar archivo")
        self.btn_browse.clicked.connect(self.select_file)
        layout.addWidget(self.btn_browse)

        self.chk_mp3 = QCheckBox("🎧 Descargar como MP3")
        layout.addWidget(self.chk_mp3)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Esperando descarga...")
        layout.addWidget(self.status_label)

        self.output_console = QTextEdit()
        self.output_console.setReadOnly(True)
        layout.addWidget(self.output_console)

        self.btn_historial = QPushButton("🕘 Ver historial")
        self.btn_historial.clicked.connect(self.ver_historial)
        layout.addWidget(self.btn_historial)

        self.download_button = QPushButton("⬇️ Iniciar descarga")
        self.download_button.clicked.connect(self.start_download)
        layout.addWidget(self.download_button)

        self.setLayout(layout)

    def select_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Seleccionar archivo de lista", "", "Text Files (*.txt)")
        if file_name:
            self.url_input.setText(file_name)

    def start_download(self):
        url_or_file = self.url_input.text().strip()
        if not url_or_file:
            self.status_label.setText("❌ Debes ingresar una URL o archivo de lista")
            return

        is_list = url_or_file.endswith(".txt")
        mp3_mode = self.chk_mp3.isChecked()

        self.worker = YTDLPWorker(url_or_file, mp3_mode, is_list, self.download_path or os.getcwd())
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.info.connect(self.output_console.append)
        self.worker.done.connect(self.on_done)
        self.worker.status.connect(self.status_label.setText)
        self.worker.start()
        self.status_label.setText("⏳ Descargando...")

    def on_done(self, message):
        self.status_label.setText(message)

    def ver_historial(self):
        try:
            with open(historial_path, "r", encoding="utf-8") as f:
                contenido = f.read()
            self.output_console.setPlainText(contenido)
            self.status_label.setText("📖 Historial cargado")
        except FileNotFoundError:
            self.output_console.setPlainText("⚠️ No hay historial disponible aún.")

    def set_download_path(self):
        carpeta = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta de descarga")
        if carpeta:
            self.download_path = carpeta
            self.path_display.setText(carpeta)
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                f.write(carpeta)

    def load_config_path(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return f.read().strip()
        return None


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = YTDLPDownloader()
    window.resize(700, 600)
    window.show()
    sys.exit(app.exec_())
