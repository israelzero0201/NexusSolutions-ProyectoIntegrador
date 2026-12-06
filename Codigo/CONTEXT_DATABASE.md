# Contexto de la base de datos (eclipse_ordenes)

- **Motor:** MariaDB 10.11 (incluido en XAMPP), tablas InnoDB con codificación utf8mb4.
- **Archivo:** `sql/eclipse_ordenes.sql`, exportado de phpMyAdmin. Crea las 6 tablas, sus llaves y sus
  relaciones; la base `eclipse_ordenes` se crea antes a mano.
- **Conexión:** `models/conexion.py` (servidor `localhost`, usuario `root`, sin contraseña).

## Tablas

| Tabla | Qué guarda | Columnas principales |
|---|---|---|
| `clientes` | Directorio de clientes | `id_cliente` (PK), `razon_social` (empresa), `persona_contacto` (nombre y apellidos), `telefono`, `email` |
| `trabajadores` | Usuarios del sistema | `id_trabajadores` (PK), `nombre`, `usuario` (único), `contrasena`, `rol` (Tecnico, Ingeniero, Administrativo, Dueño), `especialidad`, `status` (activo, inactivo) |
| `ordenes_info` | Cada venta u orden de servicio | `id_orden` (PK), `id_cliente` (FK), `tipo` (instalacion, mantenimiento), `descripcion` (proyecto), `fecha_programada`, `hora_inicio`, `status`, `concepto`, `cantidad`, `precio_unitario`, `con_iva`, `monto_total`, `monto_anticipo`, `anticipo_pagado`, `pagos` (total pagado), `id_levantada_por` (FK) |
| `ordenes_tecnicos` | Técnicos asignados a cada orden | `id_orden_tecnico` (PK), `id_trabajadores` (FK), `id_orden_trabajo` (FK); el par técnico-orden es único |
| `ordenes_direccion` | Dirección del sitio de cada orden | `id_orden_direccion` (PK), `id_orden` (FK), `calle`, `numero`, `colonia` |
| `bitacora` | Notas de avance de cada orden | `id_bitacora` (PK), `id_ordenes_info` (FK), `id_trabajadores` (FK, autor), `bitacora` (texto), `fecha`, `hora`, `status` |

## Relaciones

```
clientes       1 ── N  ordenes_info
trabajadores   1 ── N  ordenes_info        (quién levantó la orden)
ordenes_info   1 ── 1  ordenes_direccion
ordenes_info   N ── M  trabajadores        (por medio de ordenes_tecnicos)
ordenes_info   1 ── N  bitacora
trabajadores   1 ── N  bitacora            (autor de cada nota)
```

## Qué pasa al borrar o actualizar

- Si se borra una orden, se borran con ella su dirección, sus técnicos asignados y su bitácora (`ON DELETE CASCADE`).
- Si se borra al trabajador que levantó una orden, ese campo queda vacío (`ON DELETE SET NULL`).
- No se puede borrar un cliente que tenga órdenes; las demás llaves foráneas tampoco dejan borrar un registro
  en uso.
- En casi todas las relaciones, si cambia una llave primaria el cambio se copia a las tablas relacionadas (`ON UPDATE CASCADE`).

## Reglas que maneja el programa

- **Folio:** no se guarda en la base; se arma con el id y el año de la orden con el formato `OT-AAAA-NNNN`
  (por ejemplo, `OT-2026-0006`).
- **Estados:** pendiente → asignada → en_proceso → concluida; una orden cancelada o concluida ya no cambia. Al
  asignar el primer técnico, la orden pasa sola a asignada.
- **Saldo:** monto total − pagos registrados.

## Datos que trae el archivo SQL

- Solo la estructura: las 6 tablas vacías, sin usuarios ni datos. La cuenta del Dueño se crea al abrir el
  programa por primera vez.
- Los contadores `AUTO_INCREMENT` quedaron en los valores de las pruebas del equipo; por ejemplo, la siguiente
  orden será la 105.

Antes de usar la base en la empresa, conviene empezar los contadores desde 1.

## Seguridad

- Las contraseñas se guardan en texto plano; está planeado cifrarlas con bcrypt.
- La conexión usa el usuario `root`; está planeado usar un usuario con privilegios mínimos.
