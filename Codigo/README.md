# NexusSolutions-ProyectoIntegrador · Eclipcom

Aplicación de escritorio para que Eclipse Comunicaciones registre a sus clientes y dé seguimiento a sus
órdenes de servicio (en el programa se llaman "ventas"): folio, técnicos asignados, estatus, IVA, anticipo,
pagos y saldo, bitácora e impresión, con permisos por rol (Técnico, Ingeniero, Administrativo y Dueño).

Proyecto Integrador I · Universidad Tecnológica de Durango · Grupo 4°A · septiembre-diciembre de 2026

**Versión actual:** 5.4.3 (Beta 0.2.3), 6 de diciembre de 2026.

## Integrantes y roles de Scrum
* **Jesús Giovanni Beltrán Silva** - Product Owner
* **Israel Morales Cañedo** - Scrum Master
* **Martín Omar Vásquez Nájera, Carlos Manuel García García y Antonio Galarza Retana** - Equipo de desarrollo

## Estructura (MVC)

```
main.py                 Punto de entrada: crea la ventana y arranca la App (nada más)
models/                 MODELO: datos y acceso a la base de datos
    conexion.py, cliente.py, orden.py, trabajador.py
views/                  VISTA: pantallas en CustomTkinter, sin lógica de negocio
    estilos.py, selectores.py, impresion.py
    inicioSesion.py, configuracionInicial.py, menuPrincipal.py
    clientes.py, formularioCliente.py, ventas.py, formularioVenta.py
    usuarios.py, formularioUsuario.py, configuracion.py
controllers/            CONTROLADOR: permisos, validaciones y navegación
    aplicacion.py       App: configura la ventana, arranca y cambia entre pantallas
    base.py             Utilidades comunes (permisos, mensajes, autor)
    inicioSesion.py, clientes.py, ventas.py, usuarios.py, configuracion.py
settings/               Permisos por rol (permisos.py), sesión, config.json, registro de errores
                        (registro.py) y usuarios de prueba del instalador (usuarios_prueba.py)
resources/              Íconos y logotipos
sql/                    eclipse_ordenes.sql (para importar en phpMyAdmin) y schema.sql (lo usa el instalador)
tests/                  Pruebas unitarias con pytest
preparar_bd.py          Lo usa el instalador: crea la base de datos o la actualiza sin borrar datos
sincronizar_bd.py       Lo usa el instalador: compara la base existente con sql/schema.sql
requirements.txt        Librerías que necesita el programa
```

## Cómo ejecutarlo
Los requisitos y los pasos completos están en **REQUISITOS_DEL_SISTEMA.md**, y la explicación de la base de
datos, en **CONTEXT_DATABASE.md**. En corto:

1. Instala Python, XAMPP y las librerías (`pip install customtkinter mysql-connector-python`).
2. Crea la base `eclipse_ordenes` e importa `sql/eclipse_ordenes.sql`.
3. Ejecuta `python main.py`.
4. Entra con tu cuenta. Si la base no tiene ningún administrador, aparece "Bienvenido a Eclipcom" para crear
   la cuenta del Dueño.

## Pruebas

```
python -m pytest tests -v
```

Corre 12 pruebas de las reglas de negocio (permisos, flujo de estatus, folio, saldo e IVA). No necesitan datos
en la base.

## Historial de versiones (resumen)

| Versión | Cambios principales |
|---|---|
| 5.4.1 (Beta 0.2.1) | Se vuelven a aplicar las correcciones del flujo de estatus (DEF-01) y del folio OT-AAAA-NNNN (DEF-02), se agrega la carpeta `tests/` y se limpia el proyecto |
| 5.4 (Beta 0.2) | Roles acordados con el equipo: precios y pagos solo para Dueño y Administrativo, solo el Dueño administra usuarios, la primera cuenta es la del Dueño, varios técnicos por orden y tablas `ordenes_direccion` y `bitacora` |
| 5.3 (Beta 0.1) | Se retira la verificación automática de la base de datos y se corrige el instalador |
| 5.2 (Alpha 0.6.2) | Reorganización en Modelo-Vista-Controlador con carpetas en inglés |
| 5.1 (Alpha 0.6.1) | Logo de Eclipse en la hoja de impresión y tema de color "Eclipse" |
| 5 (Alpha 0.6) | Bitácora, pagos y saldo, anticipo inicial e impresión desde el navegador |
| 4 (Alpha 0.5) | Concepto libre, con o sin IVA, anticipo en pesos, dirección separada, "Levantada por", eliminar usuario con contraseña, modo claro u oscuro y color principal |
| 3.1 (Alpha 0.4.1) | Pantalla de configuración inicial para crear la primera cuenta |
| 3 (Alpha 0.4) | Acceso por niveles, módulo Usuarios y técnicos asignados |
| 2 | Pantallas según los mockups y corrección de errores de conexión, conteos y sesión |

El detalle de cada versión está en **CAMBIOS.md**.
