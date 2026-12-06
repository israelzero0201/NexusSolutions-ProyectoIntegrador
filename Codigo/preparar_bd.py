"""Crea la base de datos de Eclipcom y sus tablas.

Lo usa el instalador, pero también se puede correr a mano para reparar la base:
    python preparar_bd.py
Los datos de conexión se toman de las variables ECLIPCOM_DB_HOST, _PORT, _USER, _PASS y _NAME
(si no existen se usa localhost, 3306, root, sin contraseña, eclipse_ordenes).
Es seguro correrlo varias veces: no borra datos y NO crea ningún usuario
(el dueño se crea desde el programa la primera vez que se abre).
Si la base ya existe, la compara con sql/schema.sql y la actualiza si es distinta (ver sincronizar_bd.py).
Códigos de salida: 0 todo bien · 2 no hay conexión con MySQL · 3 error al crear la base ·
4 la base quedó lista pero con avisos (algún cambio no se pudo aplicar).
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import mysql.connector

import sincronizar_bd

RAIZ = Path(__file__).resolve().parent
ESQUEMA = RAIZ / "sql" / "schema.sql"
CONFIG_JSON = RAIZ / "settings" / "db.json"
TABLAS = ("clientes", "trabajadores", "ordenes_info", "ordenes_direccion", "ordenes_tecnicos", "bitacora")
MYSQLD_XAMPP = (r"C:\xampp\mysql\bin\mysqld.exe", r"D:\xampp\mysql\bin\mysqld.exe")


salida = print   # el instalador lo reemplaza para mostrar los mensajes en su ventana


def decir(texto):
    salida(texto)


def leer_config():
    cfg = {
        "host": os.getenv("ECLIPCOM_DB_HOST", "localhost"),
        "port": int(os.getenv("ECLIPCOM_DB_PORT", "3306") or 3306),
        "user": os.getenv("ECLIPCOM_DB_USER", "root"),
        "password": os.getenv("ECLIPCOM_DB_PASS", ""),
        "database": os.getenv("ECLIPCOM_DB_NAME", "eclipse_ordenes"),
    }
    if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", cfg["database"]):
        raise ValueError("El nombre de la base solo puede tener letras, números y guion bajo.")
    return cfg


def conectar(cfg, intentos=1, espera=2):
    ultimo = None
    for i in range(intentos):
        try:
            # use_pure=True: dentro del .exe, la versión en C de mysql-connector no logra crear el mensaje
            # de error ("Failed raising error") y el instalador no sabría que MySQL está apagado.
            return mysql.connector.connect(host=cfg["host"], port=cfg["port"], user=cfg["user"],
                                           password=cfg["password"], connection_timeout=5, use_pure=True)
        except mysql.connector.Error as e:
            ultimo = e
            if i < intentos - 1:
                time.sleep(espera)
    raise ultimo


def iniciar_xampp():
    """Si MySQL de XAMPP está instalado pero apagado, lo enciende. Regresa True si lo intentó."""
    if os.name != "nt":
        return False
    for ruta in MYSQLD_XAMPP:
        if Path(ruta).exists():
            decir(f"MySQL no responde. Intentando encender el de XAMPP ({ruta})…")
            subprocess.Popen([ruta, "--defaults-file=" + str(Path(ruta).parent / "my.ini"), "--standalone"],
                             creationflags=0x08000000, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
    return False


def sentencias(texto):
    sin_comentarios = "\n".join(l for l in texto.splitlines() if not l.strip().startswith("--"))
    return [s.strip() for s in sin_comentarios.split(";") if s.strip()]


def ejecutar(cfg, esquema=ESQUEMA, archivo_json=CONFIG_JSON):
    if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", cfg["database"]):
        decir("ERROR: El nombre de la base solo puede tener letras, números y guion bajo.")
        return 3

    try:
        cnx = conectar(cfg)
    except mysql.connector.Error as primero:
        local = cfg["host"].lower() in ("localhost", "127.0.0.1", "::1")
        if local and iniciar_xampp():
            try:
                cnx = conectar(cfg, intentos=10, espera=2)
            except mysql.connector.Error as e:
                decir(f"ERROR: no se pudo conectar con MySQL ({e}).")
                return 2
        else:
            decir(f"ERROR: no se pudo conectar con MySQL en {cfg['host']}:{cfg['port']} ({primero}).")
            decir("Enciende MySQL (por ejemplo, en el panel de XAMPP) o revisa usuario y contraseña.")
            return 2
    decir(f"Conectado a MySQL {cnx.get_server_info()} en {cfg['host']}:{cfg['port']}.")

    try:
        cur = cnx.cursor()
        bd = cfg["database"]
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{bd}` CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci")
        cur.execute(f"USE `{bd}`")
        cur.execute("select table_name from information_schema.tables where table_schema = %s", (bd,))
        ya_habia = {sincronizar_bd.txt(f[0]).lower() for f in cur.fetchall()} & set(TABLAS)
        lista = sentencias(Path(esquema).read_text(encoding="utf-8"))
        for sentencia in lista:
            cur.execute(sentencia)
        cnx.commit()
        if ya_habia:
            decir(f"Se encontró una base '{bd}' existente ({len(ya_habia)} de {len(TABLAS)} tablas). Comparando con la actual…")
            resultado = sincronizar_bd.sincronizar(cur, bd, lista, decir)
            cnx.commit()
        else:
            decir("Base de datos nueva: se crearon las tablas.")
            resultado = "nueva"
        cur.execute("select table_name from information_schema.tables where table_schema = %s", (bd,))
        existentes = {sincronizar_bd.txt(f[0]).lower() for f in cur.fetchall()}
        faltan = [t for t in TABLAS if t not in existentes]
        if faltan:
            decir("ERROR: no se pudieron crear las tablas: " + ", ".join(faltan))
            return 3
        decir(f"Base de datos '{bd}' lista con {len(TABLAS)} tablas.")
        cur.execute("select count(*) from trabajadores where status = 'activo'")
        if cur.fetchone()[0] == 0:
            decir("No hay usuarios: al abrir Eclipcom por primera vez se pedirá crear al dueño.")
        else:
            decir("La base ya tenía usuarios; se conservaron.")
        cur.close()
        cnx.close()
    except mysql.connector.Error as e:
        decir(f"ERROR al preparar la base: {e}")
        decir("Revisa que el usuario de MySQL tenga permiso para crear bases de datos y tablas.")
        return 3

    archivo_json = Path(archivo_json)
    archivo_json.parent.mkdir(parents=True, exist_ok=True)
    archivo_json.write_text(json.dumps(cfg, ensure_ascii=False, indent=4), encoding="utf-8")
    decir("Datos de conexión guardados en settings/db.json.")
    return 4 if resultado in ("con_avisos", "sin_comparar") else 0


def main():
    try:
        return ejecutar(leer_config())
    except ValueError as e:
        decir(f"ERROR: {e}")
        return 3


if __name__ == "__main__":
    sys.exit(main())
