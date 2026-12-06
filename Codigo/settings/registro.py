import datetime
import os
import traceback
from pathlib import Path

# Registro de errores: %APPDATA%\Eclipcom\errores.log (en Linux, ~/Eclipcom/errores.log).
# Sirve para saber por qué falló algo (por ejemplo, una venta que no se guarda) cuando el programa no tiene consola.
ARCHIVO = Path(os.getenv("APPDATA") or Path.home()) / "Eclipcom" / "errores.log"


def error(contexto=""):
    """Anota la excepción que se está manejando, con su detalle completo."""
    try:
        ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
        with open(ARCHIVO, "a", encoding="utf-8") as f:
            f.write(f"\n[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {contexto}\n{traceback.format_exc()}")
    except OSError:
        pass
