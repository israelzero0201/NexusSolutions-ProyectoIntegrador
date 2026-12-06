-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Servidor: localhost
-- Tiempo de generación: 04-12-2026 a las 14:38:07
-- Versión del servidor: 10.11.19-MariaDB
-- Versión de PHP: 8.5.13

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `eclipse_ordenes`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `bitacora`
--

CREATE TABLE `bitacora` (
  `id_bitacora` int(3) NOT NULL,
  `id_ordenes_info` int(3) NOT NULL,
  `id_trabajadores` int(3) NOT NULL,
  `bitacora` longtext NOT NULL,
  `fecha` date NOT NULL,
  `hora` time NOT NULL,
  `status` tinyint(1) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `clientes`
--

CREATE TABLE `clientes` (
  `id_cliente` int(3) NOT NULL,
  `razon_social` varchar(50) NOT NULL,
  `persona_contacto` text NOT NULL,
  `telefono` varchar(14) NOT NULL,
  `email` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `ordenes_direccion`
--

CREATE TABLE `ordenes_direccion` (
  `id_orden_direccion` int(3) NOT NULL,
  `id_orden` int(3) NOT NULL,
  `calle` varchar(60) NOT NULL,
  `numero` varchar(4) NOT NULL,
  `colonia` varchar(60) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `ordenes_info`
--

CREATE TABLE `ordenes_info` (
  `id_orden` int(3) NOT NULL,
  `id_cliente` int(3) NOT NULL,
  `tipo` enum('instalacion','mantenimiento') NOT NULL,
  `descripcion` varchar(200) DEFAULT NULL,
  `fecha_programada` date DEFAULT NULL,
  `hora_inicio` time DEFAULT NULL,
  `status` enum('pendiente','asignada','en_proceso','concluida','cancelada') NOT NULL DEFAULT 'pendiente',
  `monto_total` decimal(10,2) NOT NULL DEFAULT 0.00,
  `anticipo_pagado` tinyint(1) NOT NULL DEFAULT 0,
  `concepto` varchar(150) DEFAULT NULL,
  `cantidad` int(11) NOT NULL DEFAULT 1,
  `precio_unitario` decimal(10,2) DEFAULT NULL,
  `con_iva` tinyint(1) NOT NULL DEFAULT 1,
  `monto_anticipo` decimal(10,2) NOT NULL DEFAULT 0.00,
  `id_levantada_por` int(3) DEFAULT NULL,
  `pagos` decimal(10,2) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `ordenes_tecnicos`
--

CREATE TABLE `ordenes_tecnicos` (
  `id_orden_tecnico` int(3) NOT NULL,
  `id_trabajadores` int(3) NOT NULL,
  `id_orden_trabajo` int(3) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `trabajadores`
--

CREATE TABLE `trabajadores` (
  `id_trabajadores` int(2) NOT NULL,
  `nombre` varchar(60) NOT NULL,
  `usuario` varchar(30) NOT NULL,
  `contrasena` varchar(60) NOT NULL,
  `rol` enum('Tecnico','Ingeniero','Administrativo','Dueño') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_nopad_ci NOT NULL,
  `especialidad` varchar(50) DEFAULT NULL,
  `status` enum('activo','inactivo') NOT NULL DEFAULT 'activo'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `bitacora`
--
ALTER TABLE `bitacora`
  ADD PRIMARY KEY (`id_bitacora`),
  ADD KEY `idx_bitacora_orden` (`id_ordenes_info`),
  ADD KEY `idx_bitacora_trabajador` (`id_trabajadores`);

--
-- Indices de la tabla `clientes`
--
ALTER TABLE `clientes`
  ADD PRIMARY KEY (`id_cliente`);

--
-- Indices de la tabla `ordenes_direccion`
--
ALTER TABLE `ordenes_direccion`
  ADD PRIMARY KEY (`id_orden_direccion`),
  ADD KEY `fk_id_orden_direccion` (`id_orden`);

--
-- Indices de la tabla `ordenes_info`
--
ALTER TABLE `ordenes_info`
  ADD PRIMARY KEY (`id_orden`),
  ADD KEY `fk_orden_cliente` (`id_cliente`),
  ADD KEY `fk_orden_levantada_por` (`id_levantada_por`);

--
-- Indices de la tabla `ordenes_tecnicos`
--
ALTER TABLE `ordenes_tecnicos`
  ADD PRIMARY KEY (`id_orden_tecnico`),
  ADD UNIQUE KEY `uq_tecnico_orden` (`id_trabajadores`,`id_orden_trabajo`),
  ADD KEY `fk_id_trabajadores` (`id_trabajadores`) USING BTREE,
  ADD KEY `fk_id_orden_info` (`id_orden_trabajo`) USING BTREE;

--
-- Indices de la tabla `trabajadores`
--
ALTER TABLE `trabajadores`
  ADD PRIMARY KEY (`id_trabajadores`),
  ADD UNIQUE KEY `uq_personal_usuario` (`usuario`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `bitacora`
--
ALTER TABLE `bitacora`
  MODIFY `id_bitacora` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `clientes`
--
ALTER TABLE `clientes`
  MODIFY `id_cliente` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `ordenes_direccion`
--
ALTER TABLE `ordenes_direccion`
  MODIFY `id_orden_direccion` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `ordenes_info`
--
ALTER TABLE `ordenes_info`
  MODIFY `id_orden` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=105;

--
-- AUTO_INCREMENT de la tabla `ordenes_tecnicos`
--
ALTER TABLE `ordenes_tecnicos`
  MODIFY `id_orden_tecnico` int(3) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de la tabla `trabajadores`
--
ALTER TABLE `trabajadores`
  MODIFY `id_trabajadores` int(2) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `bitacora`
--
ALTER TABLE `bitacora`
  ADD CONSTRAINT `fk_bitacora_orden` FOREIGN KEY (`id_ordenes_info`) REFERENCES `ordenes_info` (`id_orden`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_bitacora_trabajador` FOREIGN KEY (`id_trabajadores`) REFERENCES `trabajadores` (`id_trabajadores`) ON UPDATE CASCADE;

--
-- Filtros para la tabla `ordenes_direccion`
--
ALTER TABLE `ordenes_direccion`
  ADD CONSTRAINT `fk_direccion_orden` FOREIGN KEY (`id_orden`) REFERENCES `ordenes_info` (`id_orden`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Filtros para la tabla `ordenes_info`
--
ALTER TABLE `ordenes_info`
  ADD CONSTRAINT `fk_orden_cliente` FOREIGN KEY (`id_cliente`) REFERENCES `clientes` (`id_cliente`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_orden_levantada_por` FOREIGN KEY (`id_levantada_por`) REFERENCES `trabajadores` (`id_trabajadores`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- Filtros para la tabla `ordenes_tecnicos`
--
ALTER TABLE `ordenes_tecnicos`
  ADD CONSTRAINT `ordenes_tecnicos_ibfk_1` FOREIGN KEY (`id_trabajadores`) REFERENCES `trabajadores` (`id_trabajadores`),
  ADD CONSTRAINT `ordenes_tecnicos_ibfk_2` FOREIGN KEY (`id_orden_trabajo`) REFERENCES `ordenes_info` (`id_orden`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
