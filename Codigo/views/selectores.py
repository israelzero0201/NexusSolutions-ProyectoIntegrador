import calendar
import datetime
import tkinter

from views.estilos import (Colors, Fonts, MESES, ctk, campo_formulario, marcar_error,
                           link_button, primary_button)

# -------------------------------------------------------------------------------------------------------------------------
#   Selectores para los campos de fecha y hora.
#   La caja de texto sigue siendo la misma (se puede escribir a mano); el botón de la derecha abre
#   un calendario o un reloj para elegir con el mouse. Regresan (marco, entrada) igual que campo_formulario.
# -------------------------------------------------------------------------------------------------------------------------

FORMATO_FECHA = "%d/%m/%Y"
DIAS = ("L", "M", "M", "J", "V", "S", "D")        # la semana empieza en lunes
ANIO_MIN, ANIO_MAX = 1900, 2100


def _leer_fecha(texto):
    texto = str(texto or "").replace(" ", "")
    for formato in (FORMATO_FECHA, "%Y-%m-%d"):
        try:
            return datetime.datetime.strptime(texto, formato).date()
        except ValueError:
            pass
    return None


def _leer_hora(texto):
    try:
        return datetime.datetime.strptime(str(texto or "").replace(" ", ""), "%H:%M").time()
    except ValueError:
        return None


def _poner_texto(entrada, texto):
    # Escribe en la caja y le quita el error si lo tenía (igual que cuando el usuario corrige a mano)
    entrada.delete(0, "end")
    if texto:
        entrada.insert(0, texto)
    if getattr(entrada, "con_error", False):
        marcar_error(entrada, "")


def _abrir_emergente(entrada, construir):
    # Ventanita sin borde debajo de la caja de texto. construir(marco, cerrar) llena el contenido.
    # Es una ventana aparte para que no se recorte dentro de diálogos pequeños (como "Registrar pago").
    if str(entrada.cget("state")) == "disabled":
        return
    raiz = entrada.winfo_toplevel()
    try:
        previo = entrada.grab_current()       # si hay un diálogo modal abierto, se le devuelve el control al cerrar
    except tkinter.TclError:
        previo = None

    ventana = ctk.CTkToplevel(raiz)
    ventana.withdraw()
    ventana.overrideredirect(True)
    ventana.configure(fg_color=Colors.BORDER)           # el color de fondo hace de borde de 1 px
    marco = ctk.CTkFrame(ventana, fg_color=Colors.SURFACE, corner_radius=0)
    marco.pack(padx=1, pady=1)

    estado = {"cerrada": False}

    def cerrar(_e=None):
        if estado["cerrada"]:
            return
        estado["cerrada"] = True
        try:
            ventana.grab_release()
        except tkinter.TclError:
            pass
        ventana.destroy()
        if previo is not None:
            try:
                if previo.winfo_exists():
                    previo.grab_set()
            except tkinter.TclError:
                pass

    construir(marco, cerrar)
    ventana.update_idletasks()
    ancho, alto = ventana.winfo_reqwidth(), ventana.winfo_reqheight()
    x = entrada.winfo_rootx()
    y = entrada.winfo_rooty() + entrada.winfo_height() + 2
    # Que no se salga de la pantalla: si no cabe abajo, se abre hacia arriba
    if x + ancho > ventana.winfo_screenwidth():
        x = max(ventana.winfo_screenwidth() - ancho - 8, 0)
    if y + alto > ventana.winfo_screenheight():
        y = max(entrada.winfo_rooty() - alto - 2, 0)
    ventana.geometry(f"+{x}+{y}")
    ventana.deiconify()
    ventana.lift()

    def clic(e):
        # Con el control capturado, un clic fuera de la ventanita llega aquí con coordenadas de pantalla
        dentro = (ventana.winfo_rootx() <= e.x_root < ventana.winfo_rootx() + ventana.winfo_width()
                  and ventana.winfo_rooty() <= e.y_root < ventana.winfo_rooty() + ventana.winfo_height())
        if not dentro:
            cerrar()

    ventana.bind("<Button-1>", clic, add="+")
    ventana.bind("<Escape>", cerrar)

    def capturar():
        if estado["cerrada"]:
            return
        try:
            ventana.focus_force()
            ventana.grab_set()
        except tkinter.TclError:
            pass
    ventana.after(60, capturar)
    return ventana


def _agregar_boton(entrada, icono, comando):
    # Botón dentro de la caja de texto, a la derecha (colores fijos: dentro de un CTkEntry no detecta bien el fondo)
    boton = ctk.CTkButton(entrada, text=icono, command=comando, width=28, height=28, corner_radius=4,
                          fg_color=Colors.SURFACE, bg_color=Colors.SURFACE, hover_color=Colors.BG,
                          text_color=Colors.LINK, font=Fonts.get(14))
    boton.place(relx=1.0, x=-6, rely=0.5, anchor="e")
    entrada.boton_selector = boton          # deshabilitar() también lo apaga
    return boton


# ----------------------------------------------------------------------
# CALENDARIO
# ----------------------------------------------------------------------
def _semanas(anio, mes):
    # Siempre 6 semanas para que el calendario no cambie de tamaño al cambiar de mes
    semanas = calendar.Calendar(firstweekday=0).monthdatescalendar(anio, mes)
    while len(semanas) < 6:
        ultimo = semanas[-1][-1]
        semanas.append([ultimo + datetime.timedelta(days=i) for i in range(1, 8)])
    return semanas


def _construir_calendario(entrada, marco, cerrar, opcional):
    seleccionada = _leer_fecha(entrada.get())
    hoy = datetime.date.today()
    estado = {"mes": (seleccionada or hoy).replace(day=1)}

    cuerpo = ctk.CTkFrame(marco, fg_color="transparent")
    cuerpo.pack(padx=10, pady=10)

    # Encabezado: « año anterior · ‹ mes anterior · Mes Año · › mes siguiente · » año siguiente
    nav = ctk.CTkFrame(cuerpo, fg_color="transparent")
    nav.pack(fill="x")
    nav.grid_columnconfigure(2, weight=1)
    lbl_mes = ctk.CTkLabel(nav, text="", font=Fonts.BODY_BOLD(), text_color=Colors.TEXT_TITLE)
    lbl_mes.grid(row=0, column=2)

    def flecha(texto, meses, columna):
        ctk.CTkButton(nav, text=texto, width=28, height=28, corner_radius=4, font=Fonts.get(14, "bold"),
                      fg_color="transparent", hover_color=Colors.BG, text_color=Colors.LINK,
                      command=lambda: mover(meses)).grid(row=0, column=columna)

    flecha("«", -12, 0)
    flecha("‹", -1, 1)
    flecha("›", 1, 3)
    flecha("»", 12, 4)

    rejilla = ctk.CTkFrame(cuerpo, fg_color="transparent")
    rejilla.pack(pady=(6, 0))
    for i, dia in enumerate(DIAS):
        ctk.CTkLabel(rejilla, text=dia, width=34, height=22, font=Fonts.get(10, "bold"),
                     text_color=Colors.TEXT_MUTED).grid(row=0, column=i, padx=1)
    botones = []
    for fila in range(6):
        for col in range(7):
            boton = ctk.CTkButton(rejilla, text="", width=34, height=30, corner_radius=6, font=Fonts.SMALL(),
                                  fg_color="transparent", hover_color=Colors.BG, text_color=Colors.TEXT_BODY,
                                  border_width=0, border_color=Colors.PRIMARY)
            boton.grid(row=fila + 1, column=col, padx=1, pady=1)
            botones.append(boton)

    def elegir(fecha):
        _poner_texto(entrada, fecha.strftime(FORMATO_FECHA))
        cerrar()
        entrada.focus()

    def limpiar():
        _poner_texto(entrada, "")
        cerrar()

    def dibujar():
        mes = estado["mes"]
        lbl_mes.configure(text=f"{MESES[mes.month - 1].capitalize()} {mes.year}")
        dias = [d for semana in _semanas(mes.year, mes.month) for d in semana]
        for boton, dia in zip(botones, dias):
            es_sel, es_hoy, fuera = dia == seleccionada, dia == hoy, dia.month != mes.month
            boton.configure(
                text=str(dia.day), command=lambda d=dia: elegir(d),
                fg_color=Colors.PRIMARY if es_sel else "transparent",
                hover_color=Colors.PRIMARY_HOVER if es_sel else Colors.BG,
                text_color=Colors.TEXT_ON_DARK if es_sel else (Colors.TEXT_MUTED if fuera else Colors.TEXT_BODY),
                border_width=1 if es_hoy and not es_sel else 0)

    def mover(meses):
        mes = estado["mes"]
        anio, indice = divmod(mes.year * 12 + mes.month - 1 + meses, 12)
        if not ANIO_MIN <= anio <= ANIO_MAX:
            return
        estado["mes"] = datetime.date(anio, indice + 1, 1)
        dibujar()

    pie = ctk.CTkFrame(cuerpo, fg_color="transparent")
    pie.pack(fill="x", pady=(6, 0))
    pie.grid_columnconfigure(1, weight=1)
    link_button(pie, "Hoy", command=lambda: elegir(hoy), width=50).grid(row=0, column=0)
    if opcional:
        link_button(pie, "Limpiar", command=limpiar, width=60, text_color=Colors.TEXT_MUTED
                    ).grid(row=0, column=2)
    dibujar()


def campo_fecha(parent, texto, placeholder="dd/mm/aaaa", ayuda="", opcional=False):
    # Caja de fecha con botón 📅 que abre un calendario. Regresa (marco, entrada)
    marco, entrada = campo_formulario(parent, texto, placeholder, ayuda=ayuda)
    _agregar_boton(entrada, "📅", lambda: _abrir_emergente(
        entrada, lambda m, cerrar: _construir_calendario(entrada, m, cerrar, opcional)))
    return marco, entrada


# ----------------------------------------------------------------------
# RELOJ (hora en formato de 24 h)
# ----------------------------------------------------------------------
def _construir_reloj(entrada, marco, cerrar, opcional):
    actual = _leer_hora(entrada.get())
    ahora = datetime.datetime.now()
    estado = {"h": actual.hour if actual else None, "m": actual.minute if actual else None}

    cuerpo = ctk.CTkFrame(marco, fg_color="transparent")
    cuerpo.pack(padx=12, pady=12)

    lbl_hora = ctk.CTkLabel(cuerpo, text="", font=Fonts.get(26, "bold"), text_color=Colors.TEXT_TITLE)
    lbl_hora.pack()
    ctk.CTkLabel(cuerpo, text="Formato de 24 horas", font=Fonts.TINY(), text_color=Colors.TEXT_MUTED
                 ).pack(pady=(0, 8))

    columnas = ctk.CTkFrame(cuerpo, fg_color="transparent")
    columnas.pack()

    def rejilla(titulo, valores, por_fila, columna, clave, ancho):
        caja = ctk.CTkFrame(columnas, fg_color="transparent")
        caja.grid(row=0, column=columna, padx=(0, 14) if columna == 0 else 0, sticky="n")
        ctk.CTkLabel(caja, text=titulo, font=Fonts.get(10, "bold"), text_color=Colors.TEXT_MUTED
                     ).grid(row=0, column=0, columnspan=por_fila, pady=(0, 4))
        botones = {}
        for i, valor in enumerate(valores):
            boton = ctk.CTkButton(caja, text=f"{valor:02d}", width=ancho, height=30, corner_radius=6,
                                  font=Fonts.SMALL(), fg_color="transparent", hover_color=Colors.BG,
                                  text_color=Colors.TEXT_BODY,
                                  command=lambda v=valor: elegir(clave, v))
            boton.grid(row=1 + i // por_fila, column=i % por_fila, padx=1, pady=1)
            botones[valor] = boton
        return botones

    horas = rejilla("HORA", range(24), 6, 0, "h", 36)
    minutos = rejilla("MINUTOS", range(0, 60, 5), 3, 1, "m", 40)

    def texto():
        h, m = estado["h"], estado["m"]
        return f"{'--' if h is None else f'{h:02d}'}:{'--' if m is None else f'{m:02d}'}"

    def dibujar():
        lbl_hora.configure(text=texto())
        for valor, boton in horas.items():
            marcado = valor == estado["h"]
            boton.configure(fg_color=Colors.PRIMARY if marcado else "transparent",
                            hover_color=Colors.PRIMARY_HOVER if marcado else Colors.BG,
                            text_color=Colors.TEXT_ON_DARK if marcado else Colors.TEXT_BODY)
        for valor, boton in minutos.items():
            marcado = valor == estado["m"]
            boton.configure(fg_color=Colors.PRIMARY if marcado else "transparent",
                            hover_color=Colors.PRIMARY_HOVER if marcado else Colors.BG,
                            text_color=Colors.TEXT_ON_DARK if marcado else Colors.TEXT_BODY)

    def elegir(clave, valor):
        estado[clave] = valor
        if clave == "h" and estado["m"] is None:
            estado["m"] = 0                       # al elegir solo la hora, los minutos quedan en 00
        dibujar()

    def aceptar():
        if estado["h"] is not None:
            _poner_texto(entrada, f"{estado['h']:02d}:{(estado['m'] or 0):02d}")
        cerrar()
        entrada.focus()

    def usar_ahora():
        # Hora actual redondeada al múltiplo de 5 más cercano que no pase de las 23:55
        minuto = min(round(ahora.minute / 5) * 5, 55)
        estado["h"], estado["m"] = ahora.hour, minuto
        dibujar()

    def limpiar():
        _poner_texto(entrada, "")
        cerrar()

    pie = ctk.CTkFrame(cuerpo, fg_color="transparent")
    pie.pack(fill="x", pady=(10, 0))
    pie.grid_columnconfigure(1, weight=1)
    link_button(pie, "Ahora", command=usar_ahora, width=50).grid(row=0, column=0)
    if opcional:
        link_button(pie, "Limpiar", command=limpiar, width=60, text_color=Colors.TEXT_MUTED).grid(row=0, column=1)
    primary_button(pie, "Aceptar", command=aceptar, icon="", width=90, height=32).grid(row=0, column=2)
    dibujar()


def campo_hora(parent, texto, placeholder="hh:mm", ayuda="", opcional=False):
    # Caja de hora con botón 🕒 que abre un reloj (hora y minutos). Regresa (marco, entrada)
    marco, entrada = campo_formulario(parent, texto, placeholder, ayuda=ayuda)
    _agregar_boton(entrada, "🕒", lambda: _abrir_emergente(
        entrada, lambda m, cerrar: _construir_reloj(entrada, m, cerrar, opcional)))
    return marco, entrada
