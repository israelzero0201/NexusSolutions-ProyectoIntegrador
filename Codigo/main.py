import tkinter
from tkinter import messagebox

from views.estilos import Colors, Sizes, apply_theme, ctk, poner_icono
from views.menuPrincipal import MainMenu

from controllers.inicioSesion import SesionControlador
from controllers.clientes import ClientesControlador
from controllers.ventas import VentasControlador
from controllers.usuarios import UsuariosControlador
from controllers.configuracion import ConfiguracionControlador

from models.trabajador import Trabajadores
from models.conexion import conexion, cursor
from models import migraciones
from settings import sesion

class App():

    def __init__(self, ventana):
        self.ventana = ventana
        # Controladores por módulo
        self.sesion = SesionControlador(self)
        self.clientes = ClientesControlador(self)
        self.ventas = VentasControlador(self)
        self.usuarios = UsuariosControlador(self)
        self.configuracion = ConfiguracionControlador(self)

        apply_theme()
        w, h = Sizes.WINDOW
        self.ventana.geometry(f"{w}x{h}")
        self.ventana.minsize(960, 600)
        # Esto maximiza la ventana por defecto
        self.ventana.after(0, self.maximizar)
        self.ventana.configure(fg_color=Colors.BG)
        self.ventana.grid_columnconfigure(0, weight=1)
        self.ventana.grid_rowconfigure(1, weight=1)
        # Intercepta el botón cerrar
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.ventana.bind("<F11>", lambda event: self.ventana.attributes("-fullscreen", not self.ventana.attributes("-fullscreen")))
        self.ventana.bind("<Escape>", lambda event: self.ventana.attributes("-fullscreen", False))
        self.main()

    # -------Utilidades--------

    def maximizar(self):
        try:
            self.ventana.state("zoomed")       
        except tkinter.TclError:
            self.ventana.attributes("-zoomed", True)    

    def borrarPantalla(self):
        for widget in self.ventana.winfo_children():
            widget.destroy()
        for i in range(5):
            self.ventana.grid_columnconfigure(i, weight=0)
            self.ventana.grid_rowconfigure(i, weight=0)

    def prepararPantalla(self):
        self.borrarPantalla()
        self.ventana.grid_columnconfigure(0, weight=1)
        self.ventana.grid_rowconfigure(0, weight=1)

    def navegacion(self):
        # Botones del menú lateral que reciben todas las vistas
        return {"on_logout": self.cerrar_sesion, "mainMenu": self.cambiar_menuPrincipal,
                "customers": self.cambiar_clientes, "orders": self.cambiar_ordenes,
                "users": self.cambiar_usuarios, "settings": self.cambiar_configuracion}

    def cerrar(self):
        # El archivo de sesión solo existe si marcó "Recordarme"; aquí solo se cierra la conexión
        if conexion is not None:
            try:
                cursor.close()
                conexion.close()
            except Exception as e:
                print(f"Error al cerrar la conexión: {e}")
        self.ventana.destroy()

    def cerrar_sesion(self):
        sesion.terminar()
        self.ventana.after(150, self.sesion.vista_inicioSesion)

    # ------Cambios de pantalla (con una pequeña pausa para que el clic termine)-------

    def cambiar_menuPrincipal(self):
        self.ventana.after(150, self.vista_menuPrincipal)

    def cambiar_clientes(self):
        self.ventana.after(150, self.clientes.vista_clientes)

    def cambiar_nuevo_cliente(self):
        self.ventana.after(150, self.clientes.vista_nuevo_cliente)

    def cambiar_editar_cliente(self, id):
        self.ventana.after(150, lambda: self.clientes.vista_editar_cliente(id))

    def cambiar_ordenes(self):
        self.ventana.after(150, self.ventas.vista_ordenes)

    def cambiar_nueva_venta(self):
        self.ventana.after(150, self.ventas.vista_nueva_venta)

    def cambiar_detalle_venta(self, id):
        self.ventana.after(150, lambda: self.ventas.vista_detalle_venta(id))

    def cambiar_usuarios(self):
        self.ventana.after(150, self.usuarios.vista_usuarios)

    def cambiar_nuevo_usuario(self):
        self.ventana.after(150, self.usuarios.vista_nuevo_usuario)

    def cambiar_editar_usuario(self, id):
        self.ventana.after(150, lambda: self.usuarios.vista_editar_usuario(id))

    def cambiar_configuracion(self):
        self.ventana.after(150, self.configuracion.vista_configuracion)

    # ------Arranque-------

    def main(self):
        if conexion is None:
            messagebox.showerror(title="Eclipcom",
                                 message="No se pudo conectar con la base de datos eclipse_ordenes.\n"
                                         "Verifica que MySQL esté encendido (XAMPP) y vuelve a abrir el programa.")
            self.ventana.destroy()
            return

        try:
            agregadas = migraciones.actualizar_bd()
            if agregadas:
                print("Columnas agregadas a la base de datos:", ", ".join(agregadas))
        except Exception as e:
            messagebox.showerror(title="Eclipcom",
                                 message=f"No se pudo actualizar la base de datos:\n{e}\n\n"
                                         "Revisa que el usuario de MySQL tenga permiso para modificar tablas.")
            self.ventana.destroy()
            return

        if not Trabajadores.hay_administrador():
            sesion.terminar()
            self.sesion.vista_configuracion_inicial()
            return
        # "Recordarme": el archivo solo trae id y usuario; el rol se vuelve a leer de la BD
        recordado = sesion.cargar()
        trabajador = Trabajadores.consultar_id(recordado.get("id")) if recordado.get("id") else None
        # trabajador = (id, nombre, usuario, rol, especialidad, status)
        if trabajador and trabajador[2] == recordado.get("usuario") and trabajador[5] == "activo":
            sesion.iniciar(trabajador[0], trabajador[2], trabajador[3], trabajador[1], recordar=True)
            self.vista_menuPrincipal()
        else:
            sesion.terminar()
            self.sesion.vista_inicioSesion()

    # ------Menú principal-------

    def vista_menuPrincipal(self):
        self.prepararPantalla()
        vista = MainMenu(self.ventana, **self.navegacion())
        vista.grid(row=0, column=0, sticky="nsew")


if __name__ == "__main__":
    ventana = ctk.CTk()
    poner_icono(ventana)
    app = App(ventana)
    ventana.mainloop()
