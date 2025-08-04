import sys
import os
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout
from PyQt5.QtCore import Qt, QTimer, QTime, QDate, QPoint, QPropertyAnimation
# from PyQt5.QtGui import QFont, QGraphicsOpacityEffect
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QGraphicsOpacityEffect

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".reloj_pos.cfg")

class RelojFlotante(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.loadPosition()
        self.initUI()
        self.startTimer()
        self.fadeIn()

    def initUI(self):
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(25, 15, 25, 15)

        # Hora
        self.labelHora = QLabel()
        self.labelHora.setAlignment(Qt.AlignCenter)
        self.labelHora.setFont(QFont("Monospace", 34, QFont.Bold))
        self.labelHora.setStyleSheet("""
            color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #00ffff, stop:1 #00ff88);
        """)

        # Separador decorativo
        self.labelLinea = QLabel("— ⏰ —")
        self.labelLinea.setAlignment(Qt.AlignCenter)
        self.labelLinea.setFont(QFont("Monospace", 18))
        self.labelLinea.setStyleSheet("color: #AAAAAA;")

        # Fecha
        self.labelFecha = QLabel()
        self.labelFecha.setAlignment(Qt.AlignCenter)
        self.labelFecha.setFont(QFont("Monospace", 16))
        self.labelFecha.setStyleSheet("color: #CCCCCC;")

        self.layout.addWidget(self.labelHora)
        self.layout.addWidget(self.labelLinea)
        self.layout.addWidget(self.labelFecha)
        self.setLayout(self.layout)

        self.setStyleSheet("""
            QWidget {
                background-color: rgba(0, 0, 0, 95);
                border-radius: 14px;
            }
        """)

        self.adjustSize()

    def startTimer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.updateDateTime)
        self.timer.start(1000)
        self.updateDateTime()

    def updateDateTime(self):
        current_time = QTime.currentTime()
        hora = current_time.toString("hh:mm:ss AP")  # Formato 12h con AM/PM
        am_pm = current_time.toString("AP")
        emoji = "🌞" if am_pm == "AM" else "🌙"
        self.labelHora.setText(f"{emoji}  {hora}  {emoji}")

        fecha = QDate.currentDate().toString("dddd, d 'de' MMMM 'de' yyyy").capitalize()
        self.labelFecha.setText(f"📅  {fecha}")
        self.adjustSize()

    def fadeIn(self):
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)
        self.anim = QPropertyAnimation(self.effect, b"opacity")
        self.anim.setDuration(1200)
        self.anim.setStartValue(0)
        self.anim.setEndValue(1)
        self.anim.start()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.oldPos = event.globalPos()
        elif event.button() == Qt.RightButton:
            self.savePosition()
            self.close()

    def mouseMoveEvent(self, event):
        delta = QPoint(event.globalPos() - self.oldPos)
        self.move(self.x() + delta.x(), self.y() + delta.y())
        self.oldPos = event.globalPos()

    def savePosition(self):
        try:
            with open(CONFIG_PATH, "w") as f:
                f.write(f"{self.x()},{self.y()}")
        except Exception as e:
            print(f"Error al guardar posición: {e}")

    def loadPosition(self):
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r") as f:
                    x, y = map(int, f.read().strip().split(","))
                    self.move(x, y)
            except Exception:
                pass

if __name__ == "__main__":
    app = QApplication(sys.argv)
    reloj = RelojFlotante()
    reloj.show()
    sys.exit(app.exec_())
