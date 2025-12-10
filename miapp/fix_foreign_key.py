# fix_foreign_key.py
import sqlite3
import os
from django.conf import settings

print("=== CORRIGIENDO FOREIGN KEY INCORRECTA ===")

# Ruta a la base de datos
db_path = os.path.join(settings.BASE_DIR, 'db.sqlite3')
print(f"Base de datos: {db_path}")

if not os.path.exists(db_path):
    print(" No se encuentra la base de datos")
    exit()

# Conectar
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("\n1. Creando nueva tabla CORRECTA...")

# Crear nueva tabla CON la Foreign Key correcta
cursor.execute("""
    CREATE TABLE miapp_post_new (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_type VARCHAR(20) NOT NULL,
        title VARCHAR(255) NOT NULL,
        genre VARCHAR(100) NOT NULL,
        tags VARCHAR(255),
        content TEXT NOT NULL,
        image_url VARCHAR(200),
        created_at DATETIME NOT NULL,
        author_id INTEGER NOT NULL,
        FOREIGN KEY (author_id) REFERENCES miapp_practica(id)
    )
""")

print("2. Copiando datos existentes (si los hay)...")


cursor.execute("SELECT COUNT(*) FROM miapp_post")
count = cursor.fetchone()[0]

if count > 0:
    print(f"   Encontrados {count} posts. Copiando...")
    
    
    cursor.execute("""
        SELECT id, post_type, title, genre, tags, content, image_url, created_at, author_id 
        FROM miapp_post
    """)
    posts = cursor.fetchall()
    
    
    for post in posts:
        cursor.execute("""
            INSERT INTO miapp_post_new 
            (id, post_type, title, genre, tags, content, image_url, created_at, author_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, post)
    
    print(f"   ✅ {len(posts)} posts copiados")
else:
    print("   No hay posts existentes para copiar")

print("3. Reemplazando tabla vieja por la nueva...")


cursor.execute("DROP TABLE miapp_post")


cursor.execute("ALTER TABLE miapp_post_new RENAME TO miapp_post")

print("4. Verificando la corrección...")


cursor.execute("PRAGMA foreign_key_list(miapp_post)")
fks = cursor.fetchall()

if fks:
    print("   ✅ Foreign Keys encontradas:")
    for fk in fks:
        print(f"      Columna: {fk[3]} -> Tabla: {fk[2]}.{fk[4]}")
else:
    print("   ⚠️ No hay Foreign Keys definidas")

# Guardar cambios
conn.commit()
conn.close()

print("\n✅ Foreign Key corregida exitosamente!")
print("La tabla miapp_post ahora apunta a miapp_practica.id")
print("\nPresiona Enter para salir...")
input()