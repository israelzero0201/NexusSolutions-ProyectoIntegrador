from controllers.base import ControladorBase
from views.inicioSesion import View_inicioSesion
from views.configuracionInicial import ConfiguracionInicial
from views.estilos import dialogo
from models.trabajador import Trabajadores
from settings import sesion
from settings.permisos import puede


def controlador_iniciarSesion(ventana, usuario, password, vista_menuPrincipal, recordar=False):
    resultado = Trabajadores.iniciarSesion(usuario, password)
    if resultado:
        # resultado = (id_trabajadores, usuario, rol, nombre)
        sesion.iniciar(resultado[0], resultado[1], resultado[2], resultado[3], recordar)
        ventana.after(150, vista_menuPrincipal)
        return True
    return False


class SesionControlador(ControladorBase):

    # ------ Vistas -------

    def vista_inicioSesion(self):
        self.prepararPantalla()
        vista = View_inicioSesion(self.ventana, controlador_iniciarSesion, self.app.vista_menuPrincipal)
        vista.grid(row=0, column=0, sticky="nsew")

    def vista_configuracion_inicial(self):
        # Solo si no hay administrador
        self.prepararPantalla()
        vista = ConfiguracionInicial(self.ventana, self.crear_primer_admin_controller,
                                     lambda: self.ventana.after(150, self.vista_inicioSesion))
        vista.grid(row=0, column=0, sticky="nsew")

    def bienvenida_admin(self):
        self.app.vista_menuPrincipal()
        dialogo(self.ventana, "¡Listo! Ya eres el dueño de Eclipcom",
                "Ahora da de alta a tu equipo (ingenieros, administrativos y técnicos) en el módulo Usuarios.",
                [("Después", None, "contorno"), ("Ir a Usuarios", self.app.cambiar_usuarios, "primario")], ancho=420)

    # ------ Controladores -------

    def crear_primer_admin_controller(self, nombre, usuario, contrasena, rol):
        # Solo funciona mientras NO exista ningún administrador; después ya no se puede usar
        if Trabajadores.hay_administrador() or not puede("editar_usuarios", rol):
            dialogo(self.ventana, "Ya existe un dueño",
                    "Inicia sesión y pide al dueño que te dé de alta en Usuarios.",
                    al_cerrar=lambda: self.ventana.after(150, self.vista_inicioSesion))
            return
        if Trabajadores.existeUsuario(usuario):
            self.respuesta_sql(False)
            return
        nuevo = Trabajadores(nombre, usuario, contrasena, rol, None, "activo")
        if not nuevo.insertar():
            self.respuesta_sql(False)
            return
        # Si el instalador lo pidió, ahora que ya existe el dueño se dan de alta los usuarios de prueba
        from settings import usuarios_prueba
        usuarios_prueba.crear_si_corresponde()
        # Se inicia sesión directo con la cuenta recién creada
        datos = Trabajadores.iniciarSesion(usuario, contrasena)
        sesion.iniciar(datos[0], datos[1], datos[2], datos[3])
        self.ventana.after(150, self.bienvenida_admin)
