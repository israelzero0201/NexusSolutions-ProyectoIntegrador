"""Compara la base de datos instalada con la que usa el programa y la actualiza si es distinta.

Cómo funciona: crea una base temporal con el esquema esperado (sql/schema.sql), lee la estructura de las dos
(columnas, índices y llaves foráneas), calcula las diferencias y las aplica a la base real.
Reglas de seguridad:
  - NUNCA borra tablas, columnas ni registros (las columnas que sobren se dejan y solo se avisa).
  - Los cambios se hacen en modo estricto: si un cambio no cabe con los datos actuales (por ejemplo, acortar una
    columna con textos más largos), MySQL lo rechaza y ese cambio se omite con un aviso.
  - Antes de cambiar algo se guarda una copia de los datos en una base de respaldo.
"""
import datetime
import re

import mysql.connector

ORDEN_ACCIONES = {"agregar_columna": 0, "indice": 1, "modificar_columna": 2, "fk": 3}


def txt(valor):
    """information_schema puede regresar bytes según la versión del conector."""
    if isinstance(valor, (bytes, bytearray)):
        return bytes(valor).decode("utf-8", "replace")
    return "" if valor is None else str(valor)


# ---------------------------------------------------------------- normalización
def normalizar_tipo(tipo):
    t = txt(tipo).lower().strip()
    m = re.match(r"^(tinyint|smallint|mediumint|int|bigint)\((\d+)\)(.*)$", t)
    if m and not (m.group(1) == "tinyint" and m.group(2) == "1"):
        t = m.group(1) + m.group(3)          # int(11) e int(3) son lo mismo; tinyint(1) se conserva
    return t


def normalizar_defecto(valor):
    if valor is None:
        return None
    d = txt(valor).strip()
    if d.upper() == "NULL":
        return None
    if len(d) >= 2 and d[0] == "'" and d[-1] == "'":
        d = d[1:-1]
    try:
        return str(float(d))                 # 0 y 0.00 son lo mismo
    except ValueError:
        return d


def normalizar_regla(regla):
    r = txt(regla).upper()
    return "RESTRICT" if r in ("", "NO ACTION") else r


# ---------------------------------------------------------------- lectura
def leer_estructura(cur, bd):
    est = {}

    def tabla(nombre):
        return est.setdefault(txt(nombre).lower(), {"columnas": {}, "indices": {}, "fks": {}})

    cur.execute("select table_name, column_name, column_type, is_nullable, column_default, extra "
                "from information_schema.columns where table_schema = %s order by table_name, ordinal_position", (bd,))
    for t, c, tipo, nulo, defecto, extra in cur.fetchall():
        tabla(t)["columnas"][txt(c).lower()] = (normalizar_tipo(tipo), txt(nulo).upper() == "YES",
                                                normalizar_defecto(defecto), "auto_increment" in txt(extra).lower())

    cur.execute("select table_name, index_name, non_unique, seq_in_index, column_name "
                "from information_schema.statistics where table_schema = %s "
                "order by table_name, index_name, seq_in_index", (bd,))
    for t, nombre, no_unico, _, col in cur.fetchall():
        idx = tabla(t)["indices"].setdefault(txt(nombre), {"cols": [], "unico": int(no_unico) == 0})
        idx["cols"].append(txt(col).lower())

    cur.execute("select k.table_name, k.constraint_name, k.column_name, k.referenced_table_name, "
                "k.referenced_column_name, r.update_rule, r.delete_rule "
                "from information_schema.key_column_usage k "
                "join information_schema.referential_constraints r on r.constraint_schema = k.constraint_schema "
                "and r.constraint_name = k.constraint_name and r.table_name = k.table_name "
                "where k.table_schema = %s and k.referenced_table_name is not null "
                "order by k.table_name, k.constraint_name, k.ordinal_position", (bd,))
    for t, nombre, col, ref_t, ref_c, upd, dele in cur.fetchall():
        fk = tabla(t)["fks"].setdefault(txt(nombre), {"cols": [], "ref_tabla": txt(ref_t).lower(), "ref_cols": [],
                                                       "update": normalizar_regla(upd), "delete": normalizar_regla(dele)})
        fk["cols"].append(txt(col).lower())
        fk["ref_cols"].append(txt(ref_c).lower())
    return est


def definiciones_columnas(cur, bd, tabla):
    """Definición exacta de cada columna, tal como la escribe el propio servidor (SHOW CREATE TABLE)."""
    cur.execute(f"SHOW CREATE TABLE `{bd}`.`{tabla}`")
    create = txt(cur.fetchone()[1])
    defs = {}
    for linea in create.splitlines():
        linea = linea.strip()
        if linea.startswith("`"):
            nombre = linea[1:linea.index("`", 1)]
            defs[nombre.lower()] = linea.rstrip(",")
    return defs


# ---------------------------------------------------------------- comparación (sin base de datos)
def _clave_fk(fk):
    return (tuple(fk["cols"]), fk["ref_tabla"], tuple(fk["ref_cols"]), fk["update"], fk["delete"])


def calcular_cambios(esperada, actual):
    """Regresa (cambios, extras). Cada cambio es un diccionario con 'tipo', 'tabla', 'texto' y sus datos."""
    cambios, extras = [], []
    for tabla, ref in esperada.items():
        act = actual.get(tabla)
        if act is None:
            continue                                        # las tablas faltantes ya las crea el esquema
        for col, ref_col in ref["columnas"].items():
            act_col = act["columnas"].get(col)
            if act_col is None:
                cambios.append({"tipo": "agregar_columna", "tabla": tabla, "columna": col,
                                "texto": f"{tabla}.{col}: columna agregada ({ref_col[0]})"})
            elif act_col != ref_col:
                partes = []
                if act_col[0] != ref_col[0]:
                    partes.append(f"tipo {act_col[0]} → {ref_col[0]}")
                if act_col[1] != ref_col[1]:
                    partes.append("acepta nulos" if ref_col[1] else "ya no acepta nulos")
                if act_col[2] != ref_col[2]:
                    partes.append(f"valor por defecto {act_col[2]} → {ref_col[2]}")
                if act_col[3] != ref_col[3]:
                    partes.append("auto numérico" if ref_col[3] else "sin auto numérico")
                cambios.append({"tipo": "modificar_columna", "tabla": tabla, "columna": col,
                                "texto": f"{tabla}.{col}: " + ", ".join(partes)})
        for col in act["columnas"]:
            if col not in ref["columnas"]:
                extras.append(f"{tabla}.{col}: columna que el programa no usa (se conserva)")

        for nombre, idx in ref["indices"].items():
            if nombre == "PRIMARY":
                actual_pk = act["indices"].get("PRIMARY")
                if actual_pk is None or actual_pk["cols"] != idx["cols"]:
                    cambios.append({"tipo": "indice", "tabla": tabla, "nombre": nombre, "cols": idx["cols"],
                                    "unico": True, "reemplaza": actual_pk is not None,
                                    "texto": f"{tabla}: llave primaria ({', '.join(idx['cols'])})"})
                continue
            if not any(n != "PRIMARY" and i["cols"] == idx["cols"] and i["unico"] == idx["unico"]
                       for n, i in act["indices"].items()):
                cambios.append({"tipo": "indice", "tabla": tabla, "nombre": nombre, "cols": idx["cols"],
                                "unico": idx["unico"], "reemplaza": nombre in act["indices"],
                                "texto": f"{tabla}: índice {'único ' if idx['unico'] else ''}{nombre} ({', '.join(idx['cols'])})"})

        for nombre, fk in ref["fks"].items():
            if any(_clave_fk(f) == _clave_fk(fk) for f in act["fks"].values()):
                continue
            quitar = [n for n, f in act["fks"].items() if f["cols"] == fk["cols"] or n == nombre]
            cambios.append({"tipo": "fk", "tabla": tabla, "nombre": nombre, "fk": fk, "quitar": quitar,
                            "texto": f"{tabla}: relación {nombre} ({', '.join(fk['cols'])} → {fk['ref_tabla']})"})
    cambios.sort(key=lambda c: ORDEN_ACCIONES[c["tipo"]])
    return cambios, extras


# ---------------------------------------------------------------- aplicación
def _cols(lista):
    return ", ".join(f"`{c}`" for c in lista)


def sentencias_de(cambio, defs):
    """SQL que aplica un cambio. 'defs' = definiciones de columna de la tabla de referencia."""
    t = cambio["tabla"]
    if cambio["tipo"] == "agregar_columna":
        return [f"ALTER TABLE `{t}` ADD COLUMN {defs[cambio['columna']]}"]
    if cambio["tipo"] == "modificar_columna":
        return [f"ALTER TABLE `{t}` MODIFY COLUMN {defs[cambio['columna']]}"]
    if cambio["tipo"] == "indice":
        if cambio["nombre"] == "PRIMARY":
            quitar = "DROP PRIMARY KEY, " if cambio["reemplaza"] else ""
            return [f"ALTER TABLE `{t}` {quitar}ADD PRIMARY KEY ({_cols(cambio['cols'])})"]
        quitar = f"DROP INDEX `{cambio['nombre']}`, " if cambio["reemplaza"] else ""
        unico = "UNIQUE " if cambio["unico"] else ""
        return [f"ALTER TABLE `{t}` {quitar}ADD {unico}KEY `{cambio['nombre']}` ({_cols(cambio['cols'])})"]
    fk = cambio["fk"]
    reglas = ""
    if fk["delete"] != "RESTRICT":
        reglas += f" ON DELETE {fk['delete']}"
    if fk["update"] != "RESTRICT":
        reglas += f" ON UPDATE {fk['update']}"
    sql = [f"ALTER TABLE `{t}` DROP FOREIGN KEY `{n}`" for n in cambio["quitar"]]
    sql.append(f"ALTER TABLE `{t}` ADD CONSTRAINT `{cambio['nombre']}` FOREIGN KEY ({_cols(fk['cols'])}) "
               f"REFERENCES `{fk['ref_tabla']}` ({_cols(fk['ref_cols'])}){reglas}")
    return sql


def aplicar_cambios(cur, cambios, defs_por_tabla, decir):
    """Aplica cada cambio por separado. Regresa cuántos fallaron."""
    cur.execute("SET SESSION sql_mode = 'STRICT_ALL_TABLES,NO_ENGINE_SUBSTITUTION'")
    fallos = 0
    for cambio in cambios:
        try:
            for sql in sentencias_de(cambio, defs_por_tabla.get(cambio["tabla"], {})):
                cur.execute(sql)
            decir(f"  ✔ {cambio['texto']}")
        except mysql.connector.Error as e:
            fallos += 1
            decir(f"  ✖ {cambio['texto']} — no se pudo aplicar: {e}")
    return fallos


def respaldar(cur, bd, tablas, decir):
    nombre = f"{bd[:40]}__resp_{datetime.datetime.now():%Y%m%d_%H%M%S}"
    try:
        cur.execute(f"CREATE DATABASE `{nombre}` CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci")
        for t in tablas:
            cur.execute(f"CREATE TABLE `{nombre}`.`{t}` AS SELECT * FROM `{bd}`.`{t}`")
        decir(f"Copia de seguridad de los datos guardada en la base '{nombre}'.")
    except mysql.connector.Error as e:
        decir(f"AVISO: no se pudo hacer la copia de seguridad ({e}). Los cambios no borran datos.")


# ---------------------------------------------------------------- flujo completo
def sincronizar(cur, bd, sentencias_esquema, decir):
    """Regresa 'igual', 'actualizada', 'con_avisos' o 'sin_comparar'."""
    ref = f"{bd[:48]}__esquema_tmp"
    try:
        cur.execute(f"DROP DATABASE IF EXISTS `{ref}`")
        cur.execute(f"CREATE DATABASE `{ref}` CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci")
    except mysql.connector.Error as e:
        decir(f"AVISO: no se pudo comparar la estructura de la base (se necesita permiso para crear una base temporal): {e}")
        return "sin_comparar"
    try:
        cur.execute(f"USE `{ref}`")
        for s in sentencias_esquema:
            cur.execute(s)
        esperada = leer_estructura(cur, ref)
        defs = {t: definiciones_columnas(cur, ref, t) for t in esperada}
    finally:
        try:
            cur.execute(f"DROP DATABASE IF EXISTS `{ref}`")
        finally:
            cur.execute(f"USE `{bd}`")

    cambios, extras = calcular_cambios(esperada, leer_estructura(cur, bd))
    for e in extras:
        decir(f"  · {e}")
    if not cambios:
        decir("La base de datos ya existe y es igual a la que usa el programa: no se cambió nada.")
        return "igual"
    decir(f"La base de datos ya existe pero es distinta a la que usa el programa ({len(cambios)} diferencias). Actualizando…")
    en_la_base = leer_estructura(cur, bd)
    respaldar(cur, bd, [t for t in esperada if t in en_la_base], decir)
    fallos = aplicar_cambios(cur, cambios, defs, decir)
    if fallos:
        decir(f"AVISO: {fallos} de {len(cambios)} cambios no se pudieron aplicar. Tus datos siguen intactos; revisa los mensajes.")
        return "con_avisos"
    decir("Base de datos actualizada: ahora es igual a la que usa el programa.")
    return "actualizada"
