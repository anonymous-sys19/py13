import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QTextEdit, QLineEdit, QGraphicsDropShadowEffect
from PyQt5.QtGui import QFont, QColor, QTextCursor
from PyQt5.QtCore import Qt, QTimer

import google.generativeai as genai
# Configura tu API KEY de Gemini
genai.configure(api_key="AIzaSyA0AJV3mrjrD0eHQmBsPimuCqcAXUND758")

model = genai.GenerativeModel("gemini-2.0-flash")
class HackerDevWidget(QWidget):
    def __init__(self):
        super().__init__()

        # === Estilo sin bordes y sin ícono en la barra de tareas ===
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet("background-color: transparent;")

        self.setGeometry(200, 200, 750, 420)

        # === Layout principal ===
        layout = QVBoxLayout()
        self.output = QTextEdit()
        self.output.setFont(QFont("Courier", 10))
        self.output.setStyleSheet("""
            background-color: rgba(0, 0, 0, 220);
            color: #00ff00;
            border-radius: 10px;
            padding: 8px;
        """)
        self.output.setReadOnly(True)
        self.add_shadow(self.output)

        self.input = QLineEdit()
        self.input.setFont(QFont("Courier", 10))
        self.input.setStyleSheet("""
            background-color: rgba(15, 15, 15, 240);
            color: #00ff00;
            border: none;
            border-radius: 5px;
            padding: 6px;
        """)
        self.input.returnPressed.connect(self.handle_input)
        self.add_shadow(self.input)

        layout.addWidget(self.output)
        layout.addWidget(self.input)
        self.setLayout(layout)

        # === Bienvenida con logo ===
        self.show_intro()

    def add_shadow(self, widget):
        effect = QGraphicsDropShadowEffect()
        effect.setColor(QColor(0, 255, 0, 180))
        effect.setBlurRadius(20)
        effect.setOffset(0, 0)
        widget.setGraphicsEffect(effect)

    def show_intro(self):
        intro = r"""
██████╗ ██╗   ██╗ █████╗  ██████╗██╗  ██╗███████╗██████╗ 
██╔══██╗██║   ██║██╔══██╗██╔════╝██║  ██║██╔════╝██╔══██╗
██████╔╝██║   ██║███████║██║     ███████║█████╗  ██████╔╝
██╔═══╝ ██║   ██║██╔══██║██║     ██╔══██║██╔══╝  ██╔═══╝ 
██║     ╚██████╔╝██║  ██║╚██████╗██║  ██║███████╗██║     
╚═╝      ╚═════╝ ╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝     
        🧠 Hacker Dev Widget - Matrix Mode
"""
        self.type_text(intro)

    def type_text(self, text, delay=10):
        self.output.clear()
        self._typed_text = text
        self._typed_index = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self._type_next_char)
        self.timer.start(delay)

    def _type_next_char(self):
        if self._typed_index < len(self._typed_text):
            char = self._typed_text[self._typed_index]
            self.output.moveCursor(QTextCursor.End)
            self.output.insertPlainText(char)
            self._typed_index += 1
        else:
            self.timer.stop()

    def handle_input(self):
        user_text = self.input.text().strip()
        if not user_text:
            return
        self.output.append(f"\n> {user_text}")
        self.input.clear()
        QApplication.processEvents()
        self.ask_gemini(user_text)

    def ask_gemini(self, prompt):
        self.output.append("🧠 Pensando...")
        QApplication.processEvents()
        try:
            system_prompt = (
                "Responde como experto en hacking y Linux. Sé directo, sin rodeos. "
                "Da comandos listos para usar y breves explicaciones si es necesario. "
                "No hagas introducciones largas. Formato tipo cheat sheet. "
            )
            full_prompt = f"{system_prompt}\n\n{prompt}"
            response = model.generate_content(full_prompt)
            reply = response.text.strip()
        except Exception as e:
            reply = f"[Error] {str(e)}"
        self.output.append(reply)
        self.output.moveCursor(QTextCursor.End)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    widget = HackerDevWidget()
    widget.show()
    sys.exit(app.exec_())
