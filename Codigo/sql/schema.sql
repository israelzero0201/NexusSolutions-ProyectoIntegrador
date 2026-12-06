-- Eclipcom: estructura de la base de datos eclipse_ordenes (tomada de sql/eclipse_ordenes.sql del código).
-- Solo crea tablas si no existen: es seguro correrlo otra vez, no borra ni cambia datos.
-- No inserta datos ni usuarios: al abrir el programa por primera vez, él mismo pide crear al dueño.

CREATE TABLE IF NOT EXISTS clientes (
  id_cliente       INT NOT NULL AUTO_INCREMENT,
  razon_social     VARCHAR(50) NOT NULL,
  persona_contacto TEXT        NOT NULL,
  telefono         VARCHAR(14) NOT NULL,
  email            VARCHAR(50) DEFAULT NULL,
  PRIMARY KEY (id_cliente)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS trabajadores (
  id_trabajadores INT NOT NULL AUTO_INCREMENT,
  nombre          VARCHAR(60) NOT NULL,
  usuario         VARCHAR(30) NOT NULL,
  contrasena      VARCHAR(60) NOT NULL,
  rol             ENUM('Tecnico','Ingeniero','Administrativo','Dueño') NOT NULL,
  especialidad    VARCHAR(50) DEFAULT NULL,
  status          ENUM('activo','inactivo') NOT NULL DEFAULT 'activo',
  PRIMARY KEY (id_trabajadores),
  UNIQUE KEY uq_personal_usuario (usuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS ordenes_info (
  id_orden         INT NOT NULL AUTO_INCREMENT,
  id_cliente       INT NOT NULL,
  tipo             ENUM('instalacion','mantenimiento') NOT NULL,
  descripcion      VARCHAR(200) DEFAULT NULL,
  fecha_programada DATE DEFAULT NULL,
  hora_inicio      TIME DEFAULT NULL,
  status           ENUM('pendiente','asignada','en_proceso','concluida','cancelada') NOT NULL DEFAULT 'pendiente',
  monto_total      DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  anticipo_pagado  TINYINT(1) NOT NULL DEFAULT 0,
  concepto         VARCHAR(150) DEFAULT NULL,
  cantidad         INT NOT NULL DEFAULT 1,
  precio_unitario  DECIMAL(10,2) DEFAULT NULL,
  con_iva          TINYINT(1) NOT NULL DEFAULT 1,
  monto_anticipo   DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  id_levantada_por INT DEFAULT NULL,
  pagos            DECIMAL(10,2) DEFAULT NULL,
  PRIMARY KEY (id_orden),
  KEY fk_orden_cliente (id_cliente),
  KEY fk_orden_levantada_por (id_levantada_por),
  CONSTRAINT fk_orden_cliente FOREIGN KEY (id_cliente) REFERENCES clientes (id_cliente) ON UPDATE CASCADE,
  CONSTRAINT fk_orden_levantada_por FOREIGN KEY (id_levantada_por) REFERENCES trabajadores (id_trabajadores) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS ordenes_direccion (
  id_orden_direccion INT NOT NULL AUTO_INCREMENT,
  id_orden           INT NOT NULL,
  calle              VARCHAR(60) NOT NULL,
  numero             VARCHAR(4)  NOT NULL,
  colonia            VARCHAR(60) NOT NULL,
  PRIMARY KEY (id_orden_direccion),
  KEY fk_id_orden_direccion (id_orden),
  CONSTRAINT fk_direccion_orden FOREIGN KEY (id_orden) REFERENCES ordenes_info (id_orden) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS ordenes_tecnicos (
  id_orden_tecnico INT NOT NULL AUTO_INCREMENT,
  id_trabajadores  INT NOT NULL,
  id_orden_trabajo INT NOT NULL,
  PRIMARY KEY (id_orden_tecnico),
  UNIQUE KEY uq_tecnico_orden (id_trabajadores, id_orden_trabajo),
  KEY fk_id_orden_info (id_orden_trabajo),
  CONSTRAINT ordenes_tecnicos_ibfk_1 FOREIGN KEY (id_trabajadores) REFERENCES trabajadores (id_trabajadores),
  CONSTRAINT ordenes_tecnicos_ibfk_2 FOREIGN KEY (id_orden_trabajo) REFERENCES ordenes_info (id_orden) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS bitacora (
  id_bitacora     INT NOT NULL AUTO_INCREMENT,
  id_ordenes_info INT NOT NULL,
  id_trabajadores INT NOT NULL,
  bitacora        LONGTEXT NOT NULL,
  fecha           DATE NOT NULL,
  hora            TIME NOT NULL,
  status          TINYINT(1) NOT NULL,
  PRIMARY KEY (id_bitacora),
  KEY idx_bitacora_orden (id_ordenes_info),
  KEY idx_bitacora_trabajador (id_trabajadores),
  CONSTRAINT fk_bitacora_orden FOREIGN KEY (id_ordenes_info) REFERENCES ordenes_info (id_orden) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_bitacora_trabajador FOREIGN KEY (id_trabajadores) REFERENCES trabajadores (id_trabajadores) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
