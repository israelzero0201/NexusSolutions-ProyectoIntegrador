import json
from pathlib import Path

import mysql.connector

# Valores de siempre (XAMPP). El instalador guarda los datos reales en settings/db.json
CONFIG = {"host": "localhost", "port": 3306, "user": "root", "password": "", "database": "eclipse_ordenes"}
_ARCHIVO = Path(__file__).resolve().parent.parent / "settings" / "db.json"
try:
    CONFIG.update(json.loads(_ARCHIVO.read_text(encoding="utf-8")))
except (OSError, json.JSONDecodeError):
    pass

conexion = None
cursor = None

try:
    # use_pure=True: dentro del .exe, la versión en C de mysql-connector falla al conectar o al reportar
    # el error ("Failed raising error"); la versión en Python funciona igual y sí reporta qué pasó.
    conexion = mysql.connector.connect(**CONFIG, use_pure=True)
    conexion.autocommit = True
    cursor = conexion.cursor(buffered=True)
except Exception as e:
    print(f"Error de conexión: {e}")
    try:
        from settings import registro
        registro.error("conexion")
    except Exception:
        pass


def deshacer():
    try:
        conexion.rollback()
    except Exception:
        pass
