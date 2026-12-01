from views.estilos import dialogo
from settings import sesion
from settings.permisos import puede, rol_actual


class ControladorBase:
    """Utilidades comunes de todos los controladores. Cada controlador recibe la App
    (ventana y navegación) para poder cambiar de pantalla."""

    def __init__(self, app):
        self.app = app

    @property
    def ventana(self):
        return self.app.ventana

    def prepararPantalla(self):
        self.app.prepararPantalla()

    def navegacion(self):
        return self.app.navegacion()

    def respuesta_sql(self, respuesta, al_aceptar=None):
        # Mockup 08: "Acción realizada con éxito"  [ACEPTAR]
        if respuesta:
            dialogo(self.ventana, "Acción realizada con éxito", al_cerrar=al_aceptar)
        else:
            dialogo(self.ventana, "No se pudo realizar la acción",
                    "Verifica los datos e inténtalo de nuevo. Si el problema sigue, "
                    "revisa la conexión con la base de datos.")

    def autor(self):
        # "Luis Hernández (Tecnico)": se usa en la bitácora y en los pagos
        datos = sesion.actual()
        return f"{datos.get('nombre') or datos.get('usuario') or 'Usuario'} ({rol_actual() or 'sin rol'})"

    def tiene_permiso(self, permiso):
        # Segunda revisión de permisos: aunque la vista oculte un botón, el controlador vuelve a checar
        if puede(permiso):
            return True
        dialogo(self.ventana, "No tienes permiso para esta acción",
                f"Tu rol ({rol_actual() or 'sin rol'}) no puede hacerlo. Pide apoyo a administración.")
        return False
