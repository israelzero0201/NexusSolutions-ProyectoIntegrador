import mysql.connector

conexion = None
cursor = None

try:
    conexion = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="eclipse_ordenes"
    )
    conexion.autocommit = True
    cursor = conexion.cursor(buffered=True)
except Exception as e:
    print(f"Error de conexión: {e}")


def deshacer():
    try:
        conexion.rollback()
    except Exception:
        pass
