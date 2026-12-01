from controllers.base import ControladorBase
from views.clientes import Customers
from views.formularioCliente import FormularioCliente
from views.estilos import dialogo
from models.cliente import Clientes


class ClientesControlador(ControladorBase):

    # ------ Vistas -------

    def vista_clientes(self):
        if not self.tiene_permiso("ver_clientes"):
            return
        self.prepararPantalla()
        vista = Customers(self.ventana, **self.navegacion(),
                          nuevo_cliente=self.app.cambiar_nuevo_cliente, editar_cliente=self.app.cambiar_editar_cliente)
        vista.grid(row=0, column=0, sticky="nsew")

    def vista_nuevo_cliente(self):
        if not self.tiene_permiso("editar_clientes"):
            return
        self.prepararPantalla()
        vista = FormularioCliente(self.ventana, **self.navegacion(), guardar=self.insertar_cliente_controller)
        vista.grid(row=0, column=0, sticky="nsew")

    def vista_editar_cliente(self, id):
        # Con "editar_clientes" se edita; con solo "ver_clientes" (técnico) se muestra en solo lectura
        if not self.tiene_permiso("ver_clientes"):
            return
        cliente = Clientes.consultar_id(id)
        if cliente is None:
            dialogo(self.ventana, "No se encontró el cliente", "Es posible que lo hayan eliminado.")
            return
        self.prepararPantalla()
        vista = FormularioCliente(self.ventana, **self.navegacion(),
                                  guardar=lambda razon, contacto, telefono, email:
                                      self.modificar_cliente_controller(id, razon, contacto, telefono, email),
                                  cliente=cliente, ver_venta=self.app.cambiar_detalle_venta)
        vista.grid(row=0, column=0, sticky="nsew")

    # ------ Controladores -------

    def insertar_cliente_controller(self, razon, contacto, telefono, email):
        if not self.tiene_permiso("editar_clientes"):
            return
        nuevo = Clientes(razon, contacto, telefono, email)
        respuesta = nuevo.insertar()
        self.respuesta_sql(respuesta, self.app.cambiar_clientes)

    def modificar_cliente_controller(self, id, razon, contacto, telefono, email):
        if not self.tiene_permiso("editar_clientes"):
            return
        modificado = Clientes(razon, contacto, telefono, email)
        respuesta = modificado.actualizar(id)
        self.respuesta_sql(respuesta, self.app.cambiar_clientes)
        del modificado
