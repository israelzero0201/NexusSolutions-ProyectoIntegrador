# Requisitos del sistema

## Programas necesarios

| Programa | Versión | Para qué |
|---|---|---|
| Windows | 10 u 11 | Sistema operativo donde se probó |
| Python | 3.10 o superior (recomendado) | Ejecutar el código. Al instalarlo, marca "Add python.exe to PATH" y deja activado "tcl/tk and IDLE" |
| XAMPP | Con MySQL / MariaDB 10.x | Servidor de base de datos en el puerto 3306 |
| Visual Studio Code | Actual | Editor, con la extensión **Python** de Microsoft |
| Navegador web | Cualquiera | Abrir la hoja de impresión de las ventas |

## Librerías de Python

| Librería | Para qué | Instalación |
|---|---|---|
| customtkinter | Interfaz gráfica | `pip install customtkinter` |
| mysql-connector-python | Conexión con MariaDB | `pip install mysql-connector-python` |
| pytest (opcional) | Correr las pruebas | `pip install pytest` |

Todo junto:

```
pip install customtkinter mysql-connector-python pytest
```

Las demás librerías que usa el código (tkinter, json, datetime, os, re, sys, base64, html, tempfile,
webbrowser, pathlib, calendar, unicodedata) ya vienen con Python.

## Preparar la base de datos

1. Abre XAMPP y pulsa **Start** en MySQL.
2. Entra a phpMyAdmin (http://localhost/phpmyadmin) y crea la base **eclipse_ordenes** con cotejamiento
   utf8mb4. El archivo SQL no crea la base, solo sus tablas.
3. Selecciónala, ve a **Importar** y carga `sql/eclipse_ordenes.sql`.
4. La conexión está en `models/conexion.py`: servidor `localhost`, usuario `root`, contraseña vacía y base
   `eclipse_ordenes`. Si tu MySQL tiene contraseña, cámbiala ahí.

**Primera cuenta:** el archivo SQL no trae usuarios. La primera vez que abras el programa aparece la pantalla
"Bienvenido a Eclipcom" para crear la cuenta del Dueño; después, el Dueño da de alta a los demás en Usuarios.

## Ejecutar en Visual Studio Code

1. **File → Open Folder** y abre la carpeta `Codigo`.
2. **Ctrl + Shift + P → Python: Select Interpreter** y elige tu Python.
3. Abre la terminal (**Ctrl + ñ**) e instala las librerías.
4. Ejecuta:

```
python main.py
```

## Pruebas

```
python -m pytest tests -v
```

## Problemas comunes

| Mensaje | Solución |
|---|---|
| `ModuleNotFoundError: No module named 'customtkinter'` | Instala las librerías en el mismo Python que eligió VS Code |
| No se pudo conectar a la base de datos | Enciende MySQL en XAMPP y revisa los datos de `models/conexion.py` |
| `Unknown database 'eclipse_ordenes'` | Crea la base e importa el archivo SQL |
| `No module named 'tkinter'` | Reinstala Python con la opción "tcl/tk and IDLE" |

## Usar el programa instalado (sin código)

Basta con Windows 10/11, XAMPP con MySQL encendido y el archivo `Instalador_Eclipcom.exe`, que crea la base
solo. Los pasos están en el manual de usuario.
