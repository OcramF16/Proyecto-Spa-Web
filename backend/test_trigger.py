import sqlite3

# Conectar a la base de datos
conn = sqlite3.connect('SPA.db')
cursor = conn.cursor()

# Listar todos los triggers existentes
cursor.execute("SELECT name FROM sqlite_master WHERE type='trigger';")
triggers = cursor.fetchall()
print("Triggers en la base de datos:")
for t in triggers:
    print(f" - {t[0]}")

# Probar si el trigger de precio de tratamiento funciona
# Suponiendo que tienes un tratamiento con id=1 y un material con id=1 y precioUnidad=10
# Insertamos una asignación de material con cantidad 5
try:
    cursor.execute("INSERT INTO material_tratamiento (cantidadNecesaria, tratamiento_idtratamiento, material_idmaterial) VALUES (?, ?, ?)",
                   (5, 1, 1))
    conn.commit()
    print("Inserción en material_tratamiento realizada.")

    # Verificar el precio del tratamiento
    cursor.execute("SELECT precio FROM tratamiento WHERE idtratamiento = 1")
    precio = cursor.fetchone()
    print(f"Precio del tratamiento 1: {precio[0] if precio else 'No encontrado'}")
except Exception as e:
    print(f"Error durante la prueba: {e}")

conn.close()