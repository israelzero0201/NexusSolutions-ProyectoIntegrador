from views.estilos import ctk, poner_icono
from controllers.aplicacion import App


if __name__ == "__main__":
    ventana = ctk.CTk()
    poner_icono(ventana)
    app = App(ventana)
    ventana.mainloop()
    