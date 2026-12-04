# NexusSolutions-ProyectoIntegrador

## Integrantes y Roles de Scrum
* **[Jesus Giovanni ]** - Product Owner .
* **[Israel ]** - Scrum Master .
* **[Antonio, Omar, Carlos]** - Equipo de Desarrollo .

## Estructura (MVC)

```
main.py                     Punto de entrada (solo abre la ventana)
modelos/                    MODELO: datos y acceso a la BD
    conexion.py, migraciones.py
    cliente.py, orden.py, trabajador.py
vistas/                     VISTA: pantallas (CustomTkinter), sin lógica de negocio
    estilos.py, impresion.py
    inicioSesion.py, configuracionInicial.py, menuPrincipal.py
    clientes.py, formularioCliente.py, ventas.py, formularioVenta.py
    usuarios.py, formularioUsuario.py, configuracion.py
controladores/              CONTROLADOR: permisos, validaciones y navegación
    aplicacion.py           App: arranque, ventana y cambio de pantallas
    base.py                 Utilidades comunes (permisos, mensajes, autor)
    inicioSesion.py, clientes.py, ventas.py, usuarios.py, configuracion.py
configuraciones/            Permisos por rol, sesión y config.json
recursos/  sql/  portafolio/
```
