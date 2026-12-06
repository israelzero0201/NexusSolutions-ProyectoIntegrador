import json
from pathlib import Path

# Usuarios de prueba para que la empresa pueda probar cada rol.
# El instalador deja settings/instalacion.json con {"usuarios_prueba": true} si se eligió crearlos.
# Se dan de alta DESPUÉS de crear al dueño (si se crearan antes, el programa ya no pediría crear al dueño),
# una sola vez, y el dueño no se incluye: ese lo crea la persona que abre el programa.
ARCHIVO = Path(__file__).resolve().parent / "instalacion.json"
# (nombre, usuario, contraseña, rol)
USUARIOS = (
    ("Ingeniero", "ingeniero", "1234", "Ingeniero"),
    ("Tecnico", "tecnico", "1234", "Tecnico"),
    ("Administrativo", "administracion", "1234", "Administrativo"),
)


def _leer():
    try:
        return json.loads(ARCHIVO.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def crear_si_corresponde():
    datos = _leer()
    if not datos.get("usuarios_prueba"):
        return []
    from models.trabajador import Trabajadores     # aquí para evitar importaciones circulares
    creados = []
    for nombre, usuario, contrasena, rol in USUARIOS:
        if not Trabajadores.existeUsuario(usuario) and Trabajadores(nombre, usuario, contrasena, rol, None, "activo").insertar():
            creados.append(usuario)
    datos["usuarios_prueba"] = False                # solo una vez
    try:
        ARCHIVO.write_text(json.dumps(datos, indent=4), encoding="utf-8")
    except OSError as e:
        print(f"No se pudo actualizar instalacion.json: {e}")
    return creados
