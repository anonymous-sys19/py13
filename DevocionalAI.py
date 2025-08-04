import sys
import sqlite3
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QTextEdit, QPushButton
from PyQt5.QtGui import QFont, QColor, QPalette, QCursor
from PyQt5.QtCore import Qt, QPropertyAnimation, QTimer, QPoint
from google import genai

client = genai.Client(api_key="AIzaSyA0AJV3mrjrD0eHQmBsPimuCqcAXUND758")

# === Obtener versículo aleatorio desde SQLite ===
def get_daily_verse():
    conn = sqlite3.connect("rvr1960.sqlite")
    cursor = conn.cursor()
    cursor.execute("SELECT b.name, v.chapter, v.verse, v.text FROM verse v JOIN book b ON v.book_id = b.id ORDER BY RANDOM() LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    if row:
        libro, cap, vers, texto = row
        referencia = f"{libro} {cap}:{vers}"
        return referencia, texto
    return None, None

# === Generar explicación automática con Gemini ===
def generar_explicacion(versiculo):
    prompt = (
        f"Actúa como un devocional para jóvenes cristianos. "
        f"Explica este versículo con un lenguaje sencillo, inspirador y alentador: {versiculo}"
    )
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        return f"Error al generar explicación: {str(e)}"

# === Estilo hacker/cyberpunk azul ===
def aplicar_estilo(widget):
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#001f3f"))  # Azul profundo cyberpunk
    palette.setColor(QPalette.Base, QColor("#001f3f"))
    palette.setColor(QPalette.Text, QColor("#66ccff"))  # Azul claro legible
    palette.setColor(QPalette.Button, QColor("#001a33"))
    palette.setColor(QPalette.ButtonText, QColor("#66ccff"))
    widget.setPalette(palette)

    widget.setStyleSheet("""
        QTextEdit {
            border: 1px solid #66ccff;
            border-radius: 10px;
            padding: 10px;
            background-color: #001f3f;
            color: #66ccff;
            font-family: 'Courier New', monospace;
            font-size: 15px;
            scrollbar-width: none;
        }
        QTextEdit::-vertical-scrollbar, QTextEdit::-horizontal-scrollbar {
            width: 0px;
            height: 0px;
        }
        QPushButton {
            background-color: #001a33;
            color: #66ccff;
            border: 1px solid #66ccff;
            padding: 6px;
            border-radius: 8px;
        }
        QPushButton:hover {
            background-color: #003366;
        }
    """)

# === Efecto de tipeo estilo terminal ===
def efecto_tipeo(texto, widget, velocidad=20):
    widget.clear()
    chars = list(texto)
    def escribir(i=0):
        if i < len(chars):
            widget.insertPlainText(chars[i])
            QTimer.singleShot(velocidad, lambda: escribir(i + 1))
    escribir()

# === Widget Devocional Futurista y Movible ===
class DevocionalWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Devocional Hacker")
        self.setFixedSize(600, 400)

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnBottomHint |
            Qt.Tool
        )

        layout = QVBoxLayout()

        self.versiculoBox = QTextEdit()
        self.versiculoBox.setReadOnly(True)
        self.versiculoBox.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.explicacionBox = QTextEdit()
        self.explicacionBox.setReadOnly(True)
        self.explicacionBox.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.refreshBtn = QPushButton("🔄 Nuevo Versículo")
        self.refreshBtn.clicked.connect(self.cargar_versiculo)

        layout.addWidget(self.versiculoBox)
        layout.addWidget(self.explicacionBox)
        layout.addWidget(self.refreshBtn)
        self.setLayout(layout)

        aplicar_estilo(self)
        self.animacion_entrada()
        self.cargar_versiculo()

        # Para mover la ventana
        self.offset = QPoint()

    def cargar_versiculo(self):
        ref, texto = get_daily_verse()
        if ref and texto:
            versiculo_completo = f"{ref}\n{texto}"
            efecto_tipeo(versiculo_completo, self.versiculoBox)
            QTimer.singleShot(1500, lambda: self.animar_explicacion(versiculo_completo))
        else:
            self.versiculoBox.setText("No se encontró el versículo.")
            self.explicacionBox.setText("")

    def animar_explicacion(self, versiculo):
        explicacion = generar_explicacion(versiculo)
        efecto_tipeo(explicacion, self.explicacionBox, velocidad=15)

    def animacion_entrada(self):
        self.setWindowOpacity(0.0)
        anim = QPropertyAnimation(self, b"windowOpacity")
        anim.setDuration(1200)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.start()
        self.anim = anim

    # === Eventos para mover la ventana ===
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.offset = event.globalPos() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.offset)

# === Ejecutar App ===
if __name__ == '__main__':
    app = QApplication(sys.argv)
    widget = DevocionalWidget()
    widget.show()
    sys.exit(app.exec_())
