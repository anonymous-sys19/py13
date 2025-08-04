import sys
import sqlite3
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QListWidget, QTextEdit, QLineEdit, QMessageBox, QTabWidget, QListWidgetItem, QComboBox, QColorDialog
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor

class BibleWidget(QWidget):
    def __init__(self):
        super().__init__()

        self.setStyleSheet(open("resources/estilos.qss", "r").read())

        # Ajustes de diseño
        self.setGeometry(100, 100, 1000, 700)
        self.setWindowTitle("Biblia - Interfaz Mejorada")

        # Conexiones a las bases de datos
        self.conn_biblia = sqlite3.connect("/home/ghostroot/Documentos/py13/rvr1960.sqlite")
        self.cursor_biblia = self.conn_biblia.cursor()

        self.conn_favoritos = sqlite3.connect("/home/ghostroot/Documentos/py13/favoritos.db")
        self.cursor_favoritos = self.conn_favoritos.cursor()
        self.cursor_favoritos.execute("""
            CREATE TABLE IF NOT EXISTS favoritos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER,
                chapter INTEGER,
                verse INTEGER,
                text TEXT,
                nota_personal TEXT,
                fecha_guardado TEXT
            )
        """)
        self.conn_favoritos.commit()

        # Pestañas
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("QTabBar::tab { padding: 10px; font-size: 14px; }")
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(10)
        self.main_layout.addWidget(self.tabs)

        # Botón para alternar entre temas
        self.theme_button = QPushButton("Cambiar Tema")
        self.theme_button.clicked.connect(self.toggle_theme)
        self.main_layout.addWidget(self.theme_button)

        # ===================== Pestaña Biblia =====================
        self.bible_tab = QWidget()
        self.tabs.addTab(self.bible_tab, "📖 Biblia")

        self.bible_layout = QHBoxLayout(self.bible_tab)
        self.left_layout = QVBoxLayout()
        self.right_layout = QVBoxLayout()

        self.books_list = QListWidget()
        self.books_list.setFont(QFont("Arial", 12))
        self.books_list.itemClicked.connect(self.load_chapters)

        # Cambiar listas por ComboBox para capítulos y versículos
        self.chapters_combo = QComboBox()
        self.chapters_combo.currentIndexChanged.connect(self.load_verses)
        self.verses_combo = QComboBox()
        self.verses_combo.currentIndexChanged.connect(self.display_verse)

        self.left_layout.addWidget(QLabel("Libros"))
        self.left_layout.addWidget(self.books_list)
        self.left_layout.addWidget(QLabel("Capítulos"))
        self.left_layout.addWidget(self.chapters_combo)
        self.left_layout.addWidget(QLabel("Versículos"))
        self.left_layout.addWidget(self.verses_combo)

        self.verse_text = QTextEdit()
        self.verse_text.setReadOnly(True)
        self.verse_text.setFont(QFont("Georgia", 14))  # Usamos una fuente más clásica para simular una Biblia
        self.verse_text.setStyleSheet("font-size: 16px; line-height: 1.5; padding: 10px;")
        self.info_label = QLabel("📖 Selecciona un libro y capítulo")
        self.info_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #333;")
        self.right_layout.insertWidget(0, self.info_label)

        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText("Añadir una nota personal...")
        self.note_input.setStyleSheet("font-size: 14px; padding: 8px;")

        self.save_fav_button = QPushButton("⭐ Guardar como favorito")
        self.save_fav_button.setStyleSheet("font-size: 14px; font-weight: bold; padding: 10px;")
        self.save_fav_button.clicked.connect(self.save_favorite)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar versículo...")
        self.search_input.setStyleSheet("font-size: 14px; padding: 8px;")
        self.search_input.returnPressed.connect(self.search_verses)

        self.search_results = QListWidget()
        self.search_results.setFont(QFont("Arial", 12))
        self.search_results.setStyleSheet("font-size: 14px; padding: 5px;")
        self.search_results.itemClicked.connect(self.display_search_result)

        self.right_layout.addWidget(QLabel("Versículo"))
        self.right_layout.addWidget(self.verse_text)
        self.right_layout.addWidget(self.note_input)
        self.right_layout.addWidget(self.save_fav_button)
        self.right_layout.addWidget(self.search_input)
        self.right_layout.addWidget(QLabel("Resultados de búsqueda"))
        self.right_layout.addWidget(self.search_results)

        self.bible_layout.addLayout(self.left_layout, 1)
        self.bible_layout.addLayout(self.right_layout, 2)

        # ===================== Pestaña Favoritos =====================
        self.fav_tab = QWidget()
        self.tabs.addTab(self.fav_tab, "⭐ Favoritos")

        self.fav_layout = QVBoxLayout(self.fav_tab)
        self.fav_list = QListWidget()
        self.fav_list.setFont(QFont("Arial", 12))
        self.fav_list.itemClicked.connect(self.display_favorite)

        self.fav_display = QTextEdit()
        self.fav_display.setReadOnly(True)
        self.fav_display.setFont(QFont("Georgia", 14))
        self.fav_display.setStyleSheet("color: #3E3E3E; padding: 10px;")

        self.fav_layout.addWidget(QLabel("Tus versículos favoritos"))
        self.fav_layout.addWidget(self.fav_list)
        self.fav_layout.addWidget(QLabel("Contenido"))
        self.fav_layout.addWidget(self.fav_display)

        self.load_books()
        self.load_favorites()

    def toggle_theme(self):
        current_theme = self.property("theme")
        new_theme = "dark" if current_theme == "light" else "light"
        self.setProperty("theme", new_theme)
        self.setStyleSheet(open("resources/estilos.qss", "r").read())

    def load_books(self):
        try:
            self.cursor_biblia.execute("SELECT id, name FROM book ORDER BY id")  # Usamos el ID para mantener el orden bíblico
            books = self.cursor_biblia.fetchall()
            self.books = {name: id for id, name in books}
            self.books_list.addItems(self.books.keys())
        except Exception as e:
            QMessageBox.critical(self, "Error al cargar libros", str(e))

    def load_chapters(self, item):
        book_name = item.text()
        self.current_book_name = book_name
        self.current_book_id = self.books[book_name]
        self.chapters_combo.clear()
        self.verses_combo.clear()
        self.verse_text.clear()
        self.info_label.setText(f"📖 {book_name}")

        self.cursor_biblia.execute(
            "SELECT DISTINCT chapter FROM verse WHERE book_id = ?",
            (self.current_book_id,)
        )
        chapters = self.cursor_biblia.fetchall()
        for chapter in chapters:
            self.chapters_combo.addItem(str(chapter[0]))

    def load_verses(self):
        chapter_text = self.chapters_combo.currentText()
        if not chapter_text.isdigit():
            self.info_label.setText("⚠️ Por favor, selecciona un capítulo válido.")
            self.verse_text.clear()
            return
        chapter = int(chapter_text)
        self.current_chapter = chapter
        self.current_verse = None
        self.verses_combo.clear()
        self.verse_text.clear()

        self.cursor_biblia.execute(
            "SELECT verse, text FROM verse WHERE book_id = ? AND chapter = ?",
            (self.current_book_id, self.current_chapter)
        )
        verses = self.cursor_biblia.fetchall()
        for num, txt in verses:
            self.verses_combo.addItem(str(num))

        # Mostrar todo el capítulo con formato mejorado y resaltar favoritos
        self.cursor_favoritos.execute(
            "SELECT text, book_id, chapter, verse FROM favoritos WHERE book_id = ? AND chapter = ?",
            (self.current_book_id, self.current_chapter)
        )
        favorites = self.cursor_favoritos.fetchall()

        chapter_text = ""
        for num, txt in verses:
            highlighted = False
            for fav_text, _, _, fav_verse in favorites:
                if fav_verse == num and fav_text in txt:
                    txt = txt.replace(fav_text, f"<span style='background-color:yellow;'>{fav_text}</span>")
                    highlighted = True
                    break
            chapter_text += f"<b>{num}.</b> {txt}\n"

        self.verse_text.setHtml(chapter_text)
        self.info_label.setText(f"📖 {self.current_book_name} - Capítulo {self.current_chapter}")

    def display_verse(self):
        verse_text = self.verses_combo.currentText()
        if not verse_text.isdigit():
            
            return
        verse_number = int(verse_text)
        self.current_verse = verse_number
        self.cursor_biblia.execute(
            "SELECT text FROM verse WHERE book_id = ? AND chapter = ? AND verse = ?",
            (self.current_book_id, self.current_chapter, self.current_verse)
        )
        result = self.cursor_biblia.fetchone()
        if result:
            self.verse_text.setText(result[0])
            self.info_label.setText(f"📖 {self.current_book_name} - Capítulo {self.current_chapter} - Versículo {self.current_verse}")

    def highlight_selection(self):
        cursor = self.verse_text.textCursor()
        if not cursor.hasSelection():
            
            return

        color = QColorDialog.getColor()
        if not color.isValid():
            return

        fmt = cursor.charFormat()
        fmt.setBackground(color)
        cursor.setCharFormat(fmt)

        # Guardar el subrayado en favoritos
        selected_text = cursor.selectedText()
        note = self.note_input.text()
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor_favoritos.execute(
            """
            INSERT INTO favoritos (book_id, chapter, verse, text, nota_personal, fecha_guardado)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                self.current_book_id,
                self.current_chapter,
                self.current_verse,
                selected_text,
                note,
                fecha
            )
        )
        self.conn_favoritos.commit()
        QMessageBox.information(self, "Guardado", "Texto subrayado y guardado como favorito.")
        self.note_input.clear()
        self.load_favorites()

    def save_favorite(self):
        text = self.verse_text.toPlainText()
        note = self.note_input.text()
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor_favoritos.execute("""
            INSERT INTO favoritos (book_id, chapter, verse, text, nota_personal, fecha_guardado)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            self.current_book_id,
            self.current_chapter,
            self.current_verse,
            text,
            note,
            fecha
        ))
        self.conn_favoritos.commit()
        QMessageBox.information(self, "Guardado", "Versículo guardado como favorito.")
        self.note_input.clear()
        self.load_favorites()

    def load_favorites(self):
        self.fav_list.clear()
        self.cursor_favoritos.execute("SELECT id, book_id, chapter, verse, text, nota_personal FROM favoritos")
        self.fav_data = self.cursor_favoritos.fetchall()
        for fav in self.fav_data:
            item = QListWidgetItem(f"{fav[4][:50]}... - {fav[2]}:{fav[3]}")
            item.setData(1, fav[0])  # Asociamos el ID del favorito al item
            self.fav_list.addItem(item)

    def display_favorite(self, item):
        fav_id = item.data(1)
        fav = next(f for f in self.fav_data if f[0] == fav_id)
        self.fav_display.setHtml(f"<span style='background-color:yellow;'>{fav[4]}</span>\n\nNota personal: {fav[5]}")

    def remove_favorite(self):
        fav_id = self.fav_list.currentItem().data(1)
        self.cursor_favoritos.execute("DELETE FROM favoritos WHERE id = ?", (fav_id,))
        self.conn_favoritos.commit()
        self.load_favorites()

    def search_verses(self):
        search_query = self.search_input.text().lower()
        self.search_results.clear()
        self.cursor_biblia.execute(
            "SELECT book_id, chapter, verse, text FROM verse WHERE LOWER(text) LIKE ?",
            (f"%{search_query}%",)
        )
        results = self.cursor_biblia.fetchall()
        for res in results:
            self.search_results.addItem(f"{res[2]}:{res[3][:50]}...")

    def display_search_result(self, item):
        search_query = item.text().split(" - ")
        if len(search_query) < 2:
            return
        chapter_verse = search_query[0]
        text_preview = search_query[1]

        chapter, verse = map(int, chapter_verse.split(":"))
        self.cursor_biblia.execute(
            "SELECT text FROM verse WHERE chapter = ? AND verse = ?",
            (chapter, verse)
        )
        result = self.cursor_biblia.fetchone()
        if result:
            self.verse_text.setText(result[0])
            self.info_label.setText(f"📖 {self.current_book_name} - Capítulo {chapter} - Versículo {verse}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    # app.setStyleSheet(open("resources/estilos.qss", "r").read())
    widget = BibleWidget()
    widget.show()
    sys.exit(app.exec_())
