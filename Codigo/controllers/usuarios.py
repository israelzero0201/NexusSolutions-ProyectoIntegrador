from controllers.base import ControladorBase
from views.usuarios import Usuarios
from views.formularioUsuario import FormularioUsuario
from views.estilos import dialogo
from models.trabajador import Trabajadores
from settings import sesion
from settings.permisos import rol_valido


class UsuariosControlador(ControladorBase):

    # ------ Vistas -------

    def vista_usuarios(self):
        if not self.tiene_permiso("ver_usuarios"):
            return
        self.prepararPantalla()
        vista = Usuarios(self.ventana, **self.navegacion(),
                         nuevo_usuario=self.app.cambiar_nuevo_usuario, editar_usuario=self.app.cambiar_editar_usuario)
        vista.grid(row=0, column=0, sticky="nsew")

    def vista_nuevo_usuario(self):
        if not self.tiene_permiso("editar_usuarios"):
            return
        self.prepararPantalla()
        vista = FormularioUsuario(self.ventana, **self.navegacion(), guardar=self.insertar_usuario_controller)
        vista.grid(row=0, column=0, sticky="nsew")

    def vista_editar_usuario(self, id):
        # Ingeniero y Administrativo entran en solo lectura; solo el Dueño puede modificar
        if not self.tiene_permiso("ver_usuarios"):
            return
        usuario = Trabajadores.consultar_id(id)
        if usuario is None:
            dialogo(self.ventana, "No se encontró el usuario", "Es posible que lo hayan eliminado.")
            return
        self.prepararPantalla()
        vista = FormularioUsuario(self.ventana, **self.navegacion(),
                                  guardar=lambda nombre, usuario_txt, contrasena, rol, especialidad, status:
                                      self.modificar_usuario_controller(id, nombre, usuario_txt, contrasena,
                                                                        rol, especialidad, status),
                                  usuario=usuario, eliminar=self.eliminar_usuario_controller)
        vista.grid(row=0, column=0, sticky="nsew")

    # ------ Controladores -------

    def insertar_usuario_controller(self, nombre, usuario, contrasena, rol, especialidad, status):
        if not self.tiene_permiso("editar_usuarios"):
            return
        if not rol_valido(rol) or not contrasena or Trabajadores.existeUsuario(usuario):
            self.respuesta_sql(False)
            return
        nuevo = Trabajadores(nombre, usuario, contrasena, rol, especialidad, status)
        respuesta = nuevo.insertar()
        self.respuesta_sql(respuesta, self.app.cambiar_usuarios)

    def eliminar_usuario_controller(self, id, contrasena):
        if not self.tiene_permiso("eliminar_usuarios"):
            return
        yo = sesion.actual().get("id")
        if id == yo:
            dialogo(self.ventana, "No puedes eliminar tu propia cuenta",
                    "Pide a otro administrador que lo haga si de verdad hace falta.")
            return
        # Se vuelve a pedir la contraseña de quien tiene la sesión abierta
        if not Trabajadores.verificarContrasena(yo, contrasena):
            dialogo(self.ventana, "Contraseña incorrecta", "No se eliminó al usuario.")
            return
        respuesta = Trabajadores.eliminar(id)
        self.respuesta_sql(respuesta, self.app.cambiar_usuarios)

    def modificar_usuario_controller(self, id, nombre, usuario, contrasena, rol, especialidad, status):
        if not self.tiene_permiso("editar_usuarios"):
            return
        if not rol_valido(rol) or Trabajadores.existeUsuario(usuario, id):
            self.respuesta_sql(False)
            return
        propio = id == sesion.actual().get("id")
        if propio:
            # Nadie cambia su propio rol ni se desactiva: se conservan los de la BD
            actual = Trabajadores.consultar_id(id)
            rol, status = actual[3], actual[5]
        modificado = Trabajadores(nombre, usuario, contrasena, rol, especialidad, status)
        respuesta = modificado.actualizar(id)
        if respuesta and propio:
            sesion.actualizar(nombre=nombre, usuario=usuario)
        self.respuesta_sql(respuesta, self.app.cambiar_usuarios)
        del modificado
