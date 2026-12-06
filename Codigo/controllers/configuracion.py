from controllers.base import ControladorBase
from views.configuracion import Configuracion
from views.estilos import Colors, aplicar_tema
from settings import generalConfiguracion


class ConfiguracionControlador(ControladorBase):

    def vista_configuracion(self):
        self.prepararPantalla()
        vista = Configuracion(self.ventana, **self.navegacion(), cambiar_tema=self.cambiar_tema)
        vista.grid(row=0, column=0, sticky="nsew")

    def cambiar_tema(self, modo, acento):
        # Se guarda en config.json, se cambian los colores y se vuelve a dibujar la pantalla
        modo, acento = aplicar_tema(modo, acento)
        generalConfiguracion.GeneralConfig.guardar("modo", modo)
        generalConfiguracion.GeneralConfig.guardar("color", acento)
        self.ventana.configure(fg_color=Colors.BG)
        self.app.cambiar_configuracion()
        
