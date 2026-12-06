import datetime

from views.estilos import Colors, Fonts, Sizes, module_card, fecha_larga, ctk, sidebar, header, tema_guardado
from settings import permisos, sesion
from models.orden import ordenTrabajo
from models.cliente import Clientes
from models.trabajador import Trabajadores

class MainMenu(ctk.CTkFrame):
    def __init__(self, master, on_logout, mainMenu, customers, orders, users, settings):
        super().__init__(master, fg_color=Colors.BG, corner_radius=0)
        master.title("Eclipcom - Menú principal")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.customers = customers
        self.orders = orders
        self.users = users
        self.settings = settings
        header(self, on_logout)
        sidebar(self, on_logout, mainMenu, customers, orders, "menu_principal", users=users, settings=settings)
        self._build_content()

    def _tarjetas(self):
        # Solo se muestran los módulos que permite el rol
        tarjetas = []
        if permisos.puede("ver_ventas"):
            tarjetas.append(("🛍", "Ventas",
                             "Registra nuevas ventas, consulta sus detalles y mantén cada proyecto al día.",
                             f"{ordenTrabajo.cantidad_ventas()} ventas registradas", "Ir a ventas", self.orders))
        if permisos.puede("ver_clientes"):
            tarjetas.append(("👥", "Clientes",
                             "Centraliza la información de tus clientes y actualiza sus datos de contacto.",
                             f"{Clientes.cantidad_clientes()} clientes registrados", "Ir a clientes", self.customers))
        if permisos.puede("ver_usuarios"):
            tarjetas.append(("👤", "Usuarios",
                             "Da de alta a tu equipo y define qué puede hacer cada quien en Eclipcom."
                             if permisos.puede("editar_usuarios")
                             else "Consulta a tu equipo de trabajo y el rol de cada quien.",
                             f"{len(Trabajadores.consultar())} usuarios registrados", "Ir a usuarios", self.users))
        if self.settings is not None:
            # Configuración: disponible para todos los roles (completa la cuadrícula 2x2)
            modo, acento = tema_guardado()
            tarjetas.append(("⚙", "Configuración",
                             "Personaliza la apariencia de Eclipcom: elige el modo claro u oscuro y el color principal.",
                             f"Tema {modo} · {acento}", "Ir a configuración", self.settings))
        return tarjetas

    def _build_content(self):
        pad = Sizes.CONTENT_PAD
        content = ctk.CTkFrame(self, fg_color=Colors.BG, corner_radius=0)
        content.grid(row=1, column=1, sticky="nsew", padx=pad, pady=pad)

        tarjetas = self._tarjetas()
        columnas = 2
        filas = (len(tarjetas) + 1) // 2
        content.grid_columnconfigure((0, 1), weight=1, uniform="cards")
        # Las filas de tarjetas se reparten todo el alto disponible
        for f in range(filas):
            content.grid_rowconfigure(3 + f, weight=1, uniform="filas", minsize=200)

        nombre = (sesion.actual().get("nombre") or "").split(" ")[0]
        ctk.CTkLabel(content, text="Inicio / Menú principal", font=Fonts.TINY(),
                     text_color=Colors.TEXT_MUTED, anchor="w").grid(row=0, column=0, columnspan=columnas, sticky="w")
        ctk.CTkLabel(content, text="Menú principal", font=Fonts.H1(),
                     text_color=Colors.TEXT_TITLE, anchor="w").grid(row=1, column=0, columnspan=columnas, sticky="w", pady=(6, 0))
        ctk.CTkLabel(content, text=f"Hola{', ' + nombre if nombre else ''}. Elige un módulo para comenzar a trabajar.",
                     font=Fonts.BODY(), text_color=Colors.TEXT_MUTED, anchor="w"
                     ).grid(row=2, column=0, columnspan=columnas, sticky="w", pady=(0, 20))

        for i, (icono, titulo, descripcion, contador, boton, comando) in enumerate(tarjetas):
            fila, col = divmod(i, 2)
            # Si queda una tarjeta sola en la última fila, ocupa todo el ancho
            sola = i == len(tarjetas) - 1 and col == 0
            padx = (0, 0) if sola else ((0, 10) if col == 0 else (10, 0))
            pady = (0, 10) if fila < filas - 1 else (0, 0)
            module_card(content, icono, titulo, descripcion, contador, boton, comando, wrap=420
                        ).grid(row=3 + fila, column=col, columnspan=2 if sola else 1,
                               sticky="nsew", padx=padx, pady=pady)

        # Mockup 02 V2: fecha de actualización debajo de las tarjetas + nivel de acceso
        ctk.CTkLabel(content, text=f"Información actualizada al {fecha_larga(datetime.date.today())}.",
                     font=Fonts.TINY(), text_color=Colors.TEXT_MUTED, anchor="w"
                     ).grid(row=3 + filas, column=0, columnspan=columnas, sticky="w", pady=(16, 0))
        ctk.CTkLabel(content, text=f"Tu rol: {permisos.rol_actual()} · {permisos.descripcion_rol()}",
                     font=Fonts.TINY(), text_color=Colors.TEXT_MUTED, anchor="w", justify="left", wraplength=700
                     ).grid(row=4 + filas, column=0, columnspan=columnas, sticky="w", pady=(4, 0))
