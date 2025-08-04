# Creamos una base de datos SQLite llamada "favoritos.db" para almacenar favoritos y reseñas
import sqlite3

# Ruta donde se guardará la base de datos de favoritos
favoritos_db_path = "/home/ghostroot/Documentos/py13/favoritos.db"

# Crear y conectar a la base de datos
conn = sqlite3.connect(favoritos_db_path)
cursor = conn.cursor()

# Crear la tabla de favoritos si no existe
cursor.execute('''
CREATE TABLE favoritos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    chapter INTEGER,
    verse INTEGER,
    text TEXT,
    nota_personal TEXT,
    fecha_guardado TEXT
);
''')

conn.commit()
conn.close()

favoritos_db_path
