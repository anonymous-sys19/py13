import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTableWidget, QTableWidgetItem,
    QMessageBox, QHeaderView, QComboBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon
from PyQt5.QtMultimedia import QSoundEffect
from pydantic_core import Url
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep
from PyQt5.QtWidgets import QGraphicsOpacityEffect


# Constantes
PASSWORD = "RFLLFMBM3HH"
LOGIN_URL = "http://192.168.1.1/html/index.html"
CLIENTS_URL = "http://192.168.1.1/html/content.html#devicemanagement"

# Ruta para el sonido (usa un sonido simple de beep)
SOUND_PATH = os.path.join(os.path.dirname(__file__), "confirm.wav")

class RouterSeleniumThread(QThread):
    finished_loading = pyqtSignal(list, list)  # online_devices, offline_devices
    error = pyqtSignal(str)

    def __init__(self):
        super().__init__()

    def run(self):
        try:
            options = Options()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")

            driver = webdriver.Chrome(options=options)

            # Login
            driver.get(LOGIN_URL)
            password_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "login_password"))
            )
            password_input.send_keys(PASSWORD)
            driver.find_element(By.ID, "login_btn").click()
            sleep(3)

            # Ir a página de dispositivos
            driver.get(CLIENTS_URL)
            sleep(3)

            # ONLINE devices
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "online_device")))
            online_divs = driver.find_elements(By.XPATH, '//*[@id="online_device"]//div[@id="data_row"]')
            online_devices = []
            for d in online_divs:
                try:
                    nombre = d.find_element(By.CLASS_NAME, "dev-table-host").text.strip()
                    mac = d.get_attribute("mac").strip()
                    ip_divs = d.find_elements(By.CLASS_NAME, "dev-table-ip")
                    ipv4 = "—"
                    for div in ip_divs:
                        if "IPv4:" in div.text:
                            ipv4 = div.text.split("IPv4:")[-1].strip()
                            break
                    tiempo = d.find_element(By.CLASS_NAME, "dev-table-time").text.strip().replace("\xa0", " ")
                    online_devices.append({
                        "nombre": nombre, "mac": mac, "ip": ipv4, "estado": tiempo
                    })
                except Exception:
                    continue

            # OFFLINE devices
            offline_divs = driver.find_elements(By.XPATH, '//*[@id="offline_device"]//div[@id="data_row"]')
            offline_devices = []
            for d in offline_divs:
                try:
                    nombre = d.find_element(By.CLASS_NAME, "dev-table-host-offline").text.strip()
                    mac = d.get_attribute("mac").strip()
                    ip_divs = d.find_elements(By.CLASS_NAME, "dev-table-ip")
                    ipv4 = "—"
                    for div in ip_divs:
                        if "IPv4:" in div.text:
                            ipv4 = div.text.split("IPv4:")[-1].strip()
                            break
                    estado = "Sin conexión"
                    offline_devices.append({
                        "nombre": nombre, "mac": mac, "ip": ipv4, "estado": estado
                    })
                except Exception:
                    continue

            driver.quit()
            self.finished_loading.emit(online_devices, offline_devices)
        except Exception as e:
            self.error.emit(str(e))


class ToggleBlockThread(QThread):
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, mac_target, bloquear):
        super().__init__()
        self.mac_target = mac_target
        self.bloquear = bloquear

    def run(self):
        try:
            options = Options()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")

            driver = webdriver.Chrome(options=options)

            # Login
            driver.get(LOGIN_URL)
            password_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "login_password"))
            )
            password_input.send_keys(PASSWORD)
            driver.find_element(By.ID, "login_btn").click()
            sleep(3)

            driver.get(CLIENTS_URL)
            sleep(3)

            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "online_device")))
            switches = driver.find_elements(By.CLASS_NAME, "access_switch")

            for sw in switches:
                mac = sw.get_attribute("mac").strip().lower()
                if mac == self.mac_target.lower():
                    clases = sw.get_attribute("class")
                    esta_activado = "switch_on" in clases

                    if self.bloquear and esta_activado:
                        sw.click()
                        self.finished.emit(f"✔ Dispositivo {mac} bloqueado.")
                    elif not self.bloquear and not esta_activado:
                        sw.click()
                        self.finished.emit(f"✔ Dispositivo {mac} desbloqueado.")
                    else:
                        estado = "bloqueado" if self.bloquear else "desbloqueado"
                        self.finished.emit(f"✔ Dispositivo {mac} ya está {estado}.")
                    driver.quit()
                    return

            driver.quit()
            self.error.emit(f"No se encontró el dispositivo con MAC {self.mac_target}")
        except Exception as e:
            self.error.emit(str(e))


class RouterControlWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🕶️ Cyber Router Control - Matrix Edition")
        self.setWindowIcon(QIcon.fromTheme("network-wireless"))
        self.resize(900, 600)

        # Fuente consola y tamaño
        font_mono = QFont("Consolas", 11)
        font_header = QFont("Consolas", 12, QFont.Bold)

        # Paleta colores Matrix (verde neón)
        self.setAutoFillBackground(True)
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor("#000000"))
        palette.setColor(QPalette.WindowText, QColor("#00ff00"))
        palette.setColor(QPalette.Base, QColor("#000000"))
        palette.setColor(QPalette.AlternateBase, QColor("#003300"))
        palette.setColor(QPalette.ToolTipBase, QColor("#00ff00"))
        palette.setColor(QPalette.ToolTipText, QColor("#00ff00"))
        palette.setColor(QPalette.Text, QColor("#00ff00"))
        palette.setColor(QPalette.Button, QColor("#001100"))
        palette.setColor(QPalette.ButtonText, QColor("#00ff00"))
        palette.setColor(QPalette.Highlight, QColor("#006600"))
        palette.setColor(QPalette.HighlightedText, QColor("#00ff00"))
        self.setPalette(palette)

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.status_label = QLabel("Cargando dispositivos...")
        self.status_label.setFont(font_mono)
        self.status_label.setStyleSheet("color: #00ff00;")
        self.layout.addWidget(self.status_label)

        # Tabla online
        self.online_table = QTableWidget(0, 4)
        self.online_table.setHorizontalHeaderLabels(["Nombre", "MAC", "IP", "Tiempo conectado"])
        self.online_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.online_table.setFont(font_mono)
        self.online_table.setStyleSheet("""
            QHeaderView::section { background-color: #003300; color: #00ff00; }
            QTableWidget { background-color: #000000; color: #00ff00; gridline-color: #006600; }
            QTableWidget::item:selected { background-color: #006600; color: #00ff00; }
        """)
        self.layout.addWidget(QLabel("📡 Dispositivos Conectados (Online)").setFont(font_header))
        self.layout.addWidget(self.online_table)

        # Tabla offline
        self.offline_table = QTableWidget(0, 4)
        self.offline_table.setHorizontalHeaderLabels(["Nombre", "MAC", "IP", "Estado"])
        self.offline_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.offline_table.setFont(font_mono)
        self.offline_table.setStyleSheet("""
            QHeaderView::section { background-color: #003300; color: #00ff00; }
            QTableWidget { background-color: #000000; color: #00ff00; gridline-color: #006600; }
            QTableWidget::item:selected { background-color: #006600; color: #00ff00; }
        """)
        self.layout.addWidget(QLabel("💤 Dispositivos Desconectados (Offline)").setFont(font_header))
        self.layout.addWidget(self.offline_table)

        # Control bloqueo
        control_layout = QHBoxLayout()
        self.layout.addLayout(control_layout)

        label_select = QLabel("Selecciona dispositivo:")
        label_select.setFont(font_mono)
        label_select.setStyleSheet("color: #00ff00;")
        control_layout.addWidget(label_select)

        

        self.device_combo = QComboBox()
        self.device_combo.setFont(font_mono)
        self.device_combo.setStyleSheet("""
            QComboBox { background-color: #001100; color: #00ff00; }
            QComboBox QAbstractItemView { background-color: #000000; selection-background-color: #006600; }
        """)
        control_layout.addWidget(self.device_combo)

        label_action = QLabel("Acción:")
        label_action.setFont(font_mono)
        label_action.setStyleSheet("color: #00ff00;")
        control_layout.addWidget(label_action)

        self.action_combo = QComboBox()
        self.action_combo.setFont(font_mono)
        self.action_combo.setStyleSheet("""
            QComboBox { background-color: #001100; color: #00ff00; }
            QComboBox QAbstractItemView { background-color: #000000; selection-background-color: #006600; }
        """)
        self.action_combo.addItems(["bloquear", "desbloquear"])
        control_layout.addWidget(self.action_combo)

        self.btn_apply = QPushButton("Aplicar")
        self.btn_apply.setFont(font_mono)
        self.btn_apply.setStyleSheet("""
            QPushButton { background-color: #004400; color: #00ff00; border-radius: 5px; padding: 6px; }
            QPushButton:hover { background-color: #007700; }
            QPushButton:pressed { background-color: #003300; }
        """)
        control_layout.addWidget(self.btn_apply)

        self.btn_apply.clicked.connect(self.handle_toggle_block)

        self.devices_map = {}  # index → device dict {nombre, mac, ip, estado}

        # Sonido de confirmación
        self.sound = QSoundEffect()
        if os.path.exists(SOUND_PATH):
            self.sound.setSource(Url.fromLocalFile(SOUND_PATH))
        else:
            self.sound = None  # No sonido si no existe

        # Animación fade-in para status label
        # luego en tu init:
        self.opacity_effect = QGraphicsOpacityEffect(self.status_label)
        self.status_label.setGraphicsEffect(self.opacity_effect)

        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(1500)
        self.anim.setStartValue(0)
        self.anim.setEndValue(1)
        self.anim.setEasingCurve(QEasingCurve.InOutCubic)
        self.anim.start()

        self.load_devices()

    def load_devices(self):
        self.status_label.setText("🕶️ Cargando dispositivos desde router...")
        self.thread = RouterSeleniumThread()
        self.thread.finished_loading.connect(self.update_devices)
        self.thread.error.connect(self.show_error)
        self.thread.start()

    def update_devices(self, online_devices, offline_devices):
        self.status_label.setText(f"✔ Dispositivos cargados. Online: {len(online_devices)} | Offline: {len(offline_devices)}")

        self.online_table.setRowCount(0)
        self.offline_table.setRowCount(0)
        self.device_combo.clear()
        self.devices_map.clear()

        idx = 0
        for d in online_devices:
            self.online_table.insertRow(idx)
            self.online_table.setItem(idx, 0, QTableWidgetItem(d["nombre"]))
            self.online_table.setItem(idx, 1, QTableWidgetItem(d["mac"]))
            self.online_table.setItem(idx, 2, QTableWidgetItem(d["ip"]))
            self.online_table.setItem(idx, 3, QTableWidgetItem(d["estado"]))
            self.device_combo.addItem(f'{d["nombre"]} ({d["mac"]})')
            self.devices_map[idx] = d
            idx += 1

        for d in offline_devices:
            row = self.offline_table.rowCount()
            self.offline_table.insertRow(row)
            self.offline_table.setItem(row, 0, QTableWidgetItem(d["nombre"]))
            self.offline_table.setItem(row, 1, QTableWidgetItem(d["mac"]))
            self.offline_table.setItem(row, 2, QTableWidgetItem(d["ip"]))
            self.offline_table.setItem(row, 3, QTableWidgetItem(d["estado"]))
            self.device_combo.addItem(f'[Offline] {d["nombre"]} ({d["mac"]})')
            self.devices_map[idx] = d
            idx += 1

    def show_error(self, message):
        self.status_label.setText(f"❌ Error: {message}")
        QMessageBox.critical(self, "Error", message)

    def handle_toggle_block(self):
        idx = self.device_combo.currentIndex()
        if idx == -1:
            QMessageBox.warning(self, "Atención", "Selecciona un dispositivo primero.")
            return
        device = self.devices_map.get(idx)
        if not device:
            QMessageBox.warning(self, "Atención", "Dispositivo no encontrado.")
            return
        action = self.action_combo.currentText()
        bloquear = action == "bloquear"
        self.status_label.setText(f"⚙️ {action.capitalize()} dispositivo {device['mac']}...")

        self.toggle_thread = ToggleBlockThread(device['mac'], bloquear)
        self.toggle_thread.finished.connect(self.on_toggle_finished)
        self.toggle_thread.error.connect(self.show_error)
        self.toggle_thread.start()

    def on_toggle_finished(self, msg):
        self.status_label.setText(msg)
        if self.sound:
            self.sound.play()
        self.load_devices()  # Recargar estado


if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = RouterControlWidget()
    widget.show()
    sys.exit(app.exec_())
