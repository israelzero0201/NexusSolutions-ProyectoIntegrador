import datetime

from controllers.base import ControladorBase
from views.ventas import Ventas
from views.formularioVenta import FormularioVenta
from views.estilos import dinero, dialogo
from views import impresion
from models.orden import ordenTrabajo
from models.cliente import Clientes
from models.trabajador import Trabajadores
from settings.permisos import puede, CAMPOS_VENTA_PARCIAL, ESTADOS_SOLO_GESTION


class VentasControlador(ControladorBase):

    # ------ Vistas -------

    def vista_ordenes(self, mensaje=None):
        if not self.tiene_permiso("ver_ventas"):
            return
        self.prepararPantalla()
        vista = Ventas(self.ventana, **self.navegacion(),
                       nueva_venta=self.app.cambiar_nueva_venta,
                       ver_detalle=lambda venta: self.app.cambiar_detalle_venta(venta["id"]),
                       mensaje=mensaje)
        vista.grid(row=0, column=0, sticky="nsew")

    def vista_nueva_venta(self):
        if not self.tiene_permiso("crear_ventas"):
            return
        self.prepararPantalla()
        vista = FormularioVenta(self.ventana, **self.navegacion(), guardar=self.insertar_venta_controller)
        vista.grid(row=0, column=0, sticky="nsew")

    def vista_detalle_venta(self, id):
        if not self.tiene_permiso("ver_ventas"):
            return
        venta = ordenTrabajo.consultar_id(id)
        if venta is None:
            dialogo(self.ventana, "No se encontró la venta", "Es posible que la hayan eliminado.")
            return
        self.prepararPantalla()
        vista = FormularioVenta(self.ventana, **self.navegacion(),
                                guardar=lambda datos: self.modificar_venta_controller(venta, datos),
                                venta=venta, cambiar_estado=self.cambiar_estado_controller,
                                asignar_tecnico=self.asignar_tecnico_controller,
                                quitar_tecnico=self.quitar_tecnico_controller,
                                registrar_pago=self.registrar_pago_controller,
                                quitar_pago=self.quitar_pago_controller,
                                agregar_nota=self.agregar_nota_controller,
                                borrar_bitacora=self.borrar_bitacora_controller,
                                imprimir=self.imprimir_venta_controller)
        vista.grid(row=0, column=0, sticky="nsew")


    # ------ Controladores -------
    # Grupo de permiso de cada dato de la venta (ver CAMPOS_VENTA_PARCIAL en permisos.py)
    GRUPOS_VENTA = {"id_cliente": "cliente", "proyecto": "proyecto", "tipo": "proyecto", "fecha": "fecha",
                    "hora": "hora", "calle": "direccion", "numero": "direccion", "colonia": "direccion",
                    "concepto": "concepto", "cantidad": "concepto", "precio_unitario": "concepto",
                    "con_iva": "concepto", "monto": "concepto", "monto_anticipo": "anticipo", "status": "estado"}

    def orden_desde(self, datos, anticipo_pagado, pagos=None, bitacora=None):
        return ordenTrabajo(datos["id_cliente"], datos["tipo"],
                            ordenTrabajo.componer_direccion(datos["calle"], datos["numero"], datos["colonia"]),
                            datos["proyecto"], datos["fecha"], datos["hora"], datos["status"], datos["monto"],
                            anticipo_pagado,
                            concepto=datos["concepto"], cantidad=datos["cantidad"],
                            precioUnitario=datos["precio_unitario"], conIva=datos["con_iva"],
                            montoAnticipo=datos["monto_anticipo"], calle=datos["calle"], numero=datos["numero"],
                            colonia=datos["colonia"], levantadaPor=datos["levantada_por"],
                            pagos=pagos, bitacora=bitacora)

    def insertar_venta_controller(self, datos):
        if not self.tiene_permiso("crear_ventas"):
            return
        if not puede("registrar_pagos"):
            datos["monto_anticipo"] = 0     # el anticipo solo lo registra administración
        if not puede("ver_dinero"):
            # Quien no ve dinero no pone precio: la venta queda en $0.00 y administración lo captura después
            datos.update(monto=0.0, precio_unitario=0.0, con_iva=True, monto_anticipo=0)
        if not puede("asignar_tecnicos"):
            datos["id_tecnico"] = None
        if not (datos.get("levantada_por") or "").strip() or datos["monto_anticipo"] > datos["monto"]:
            self.respuesta_sql(False)
            return
        datos["status"] = "pendiente"
        # El anticipo inicial es el primer pago del historial, con su fecha
        pagos = []
        if datos["monto_anticipo"] > 0:
            fecha_pago = datos.get("fecha_anticipo") or datos["fecha"]
            pagos.append({"fecha": fecha_pago.isoformat(), "monto": round(float(datos["monto_anticipo"]), 2),
                          "tipo": "Anticipo", "registro": self.autor(), "nota": ""})
        # Notas iniciales: primera entrada de la bitácora con autor y fecha
        bitacora = ordenTrabajo.entradaBitacora(self.autor(), datos["notas"]) if datos.get("notas") else None
        nueva = self.orden_desde(datos, 1 if pagos else 0, pagos, bitacora)
        if not nueva.crearOrden():
            self.respuesta_sql(False)
            return
        folio = ordenTrabajo.folio(nueva.idOrden, datos["fecha"])
        mensaje = f"Venta {folio} guardada correctamente."
        # Técnico desde el registro (opcional; también se puede asignar después en el detalle)
        if datos.get("id_tecnico"):
            tecnico = Trabajadores.consultar_id(datos["id_tecnico"])
            if tecnico and ordenTrabajo.asignarTecnico(nueva.idOrden, datos["id_tecnico"]):
                mensaje = f"Venta {folio} guardada y asignada a {tecnico[1]}."
            else:
                mensaje = f"Venta {folio} guardada. No se pudo asignar el técnico; asígnalo desde el detalle."
        self.ventana.after(150, lambda: self.vista_ordenes(mensaje))

    def modificar_venta_controller(self, venta, datos):
        if not self.tiene_permiso("editar_ventas_parcial"):
            return
        # Los pagos se manejan aparte (Registrar pago); aquí no se cambian
        datos["monto_anticipo"] = venta["monto_anticipo"]
        # venta = diccionario de ordenTrabajo.consultar_id(); datos = lo que manda el formulario
        if not puede("editar_ventas"):
            # Edición parcial: lo que no está en CAMPOS_VENTA_PARCIAL se queda como estaba en la BD
            for campo, grupo in self.GRUPOS_VENTA.items():
                if grupo not in CAMPOS_VENTA_PARCIAL:
                    datos[campo] = venta[campo]
            if datos["status"] != venta["status"] and datos["status"] in ESTADOS_SOLO_GESTION:
                self.tiene_permiso("editar_ventas")     # muestra el aviso de sin permiso
                return
        if not puede("ver_dinero"):
            # Aunque alguien mande montos, sin acceso a dinero se conserva lo que ya estaba en la BD
            for campo in ("cantidad", "precio_unitario", "con_iva", "monto"):
                datos[campo] = venta[campo]
        # Quién levantó la venta no cambia; solo se puede llenar si estaba vacío
        if venta["levantada_por"]:
            datos["levantada_por"] = venta["levantada_por"]
        if datos["status"] not in ordenTrabajo.statusPermitidos(venta["status"]) \
                or float(datos["monto_anticipo"] or 0) > float(datos["monto"] or 0):
            self.respuesta_sql(False)
            return
        # anticipo_pagado: 1 si dejó anticipo; si no se tocó el anticipo se respeta lo que había
        if float(datos["monto_anticipo"] or 0) == float(venta["monto_anticipo"] or 0):
            anticipo_pagado = venta["anticipo_pagado"]
        else:
            anticipo_pagado = 1 if float(datos["monto_anticipo"]) > 0 else 0
        modificada = self.orden_desde(datos, anticipo_pagado)
        respuesta = modificada.actualizarOrden(venta["id"])
        self.respuesta_sql(respuesta, self.app.cambiar_ordenes)
        del modificada

    def cambiar_estado_controller(self, id, status):
        if not self.tiene_permiso("editar_ventas_parcial"):
            return
        if status in ESTADOS_SOLO_GESTION and not self.tiene_permiso("editar_ventas"):
            return
        respuesta = ordenTrabajo.cambiarStatus(id, status)
        self.respuesta_sql(respuesta, lambda: self.app.cambiar_detalle_venta(id))

    def asignar_tecnico_controller(self, id_orden, id_trabajador):
        if not self.tiene_permiso("asignar_tecnicos"):
            return
        respuesta = ordenTrabajo.asignarTecnico(id_orden, id_trabajador)
        self.respuesta_sql(respuesta, lambda: self.app.cambiar_detalle_venta(id_orden))

    def quitar_tecnico_controller(self, id_orden, id_trabajador):
        if not self.tiene_permiso("asignar_tecnicos"):
            return
        respuesta = ordenTrabajo.quitarTecnico(id_orden, id_trabajador)
        self.respuesta_sql(respuesta, lambda: self.app.cambiar_detalle_venta(id_orden))


    def registrar_pago_controller(self, id_orden, pago):
        if not self.tiene_permiso("registrar_pagos"):
            return
        pago = dict(pago, registro=self.autor())
        respuesta = ordenTrabajo.agregarPago(id_orden, pago)
        if respuesta:
            # Queda anotado en la bitácora junto con lo que resta
            saldo = ordenTrabajo.estadoDeCuenta(ordenTrabajo.consultar_id(id_orden))["saldo"]
            fecha = datetime.date.fromisoformat(pago["fecha"]).strftime("%d/%m/%Y")
            ordenTrabajo.agregarNota(id_orden, self.autor(),
                                     f"Registró {pago['tipo'].lower()} de {dinero(pago['monto'])} con fecha {fecha}. "
                                     f"Saldo pendiente: {dinero(saldo)}.")
        self.respuesta_sql(respuesta, lambda: self.app.cambiar_detalle_venta(id_orden))

    def quitar_pago_controller(self, id_orden, indice):
        if not self.tiene_permiso("eliminar_pagos"):
            return
        quitado = ordenTrabajo.quitarPago(id_orden, indice)
        if quitado:
            try:
                fecha = datetime.date.fromisoformat(quitado.get("fecha", "")).strftime("%d/%m/%Y")
            except ValueError:
                fecha = quitado.get("fecha", "")
            ordenTrabajo.agregarNota(id_orden, self.autor(),
                                     f"Quitó el {quitado.get('tipo', 'pago').lower()} de {dinero(quitado['monto'])} "
                                     f"del {fecha}.")
        self.respuesta_sql(quitado is not None, lambda: self.app.cambiar_detalle_venta(id_orden))

    def agregar_nota_controller(self, id_orden, texto):
        # Regresa la bitácora actualizada (o None si no se pudo) para mostrarla sin recargar la pantalla
        if not self.tiene_permiso("escribir_bitacora") or not texto.strip():
            return None
        if not ordenTrabajo.agregarNota(id_orden, self.autor(), texto):
            self.respuesta_sql(False)
            return None
        return ordenTrabajo.bitacoraDe(id_orden)

    def borrar_bitacora_controller(self, id_orden):
        if not self.tiene_permiso("eliminar_bitacora"):
            return None
        if not ordenTrabajo.borrarBitacora(id_orden, self.autor()):
            self.respuesta_sql(False)
            return None
        return ordenTrabajo.bitacoraDe(id_orden)

    def imprimir_venta_controller(self, id_orden):
        if not self.tiene_permiso("imprimir_ventas"):
            return
        venta = ordenTrabajo.consultar_id(id_orden)
        if venta is None:
            self.respuesta_sql(False)
            return
        try:
            impresion.imprimir_venta(venta, Clientes.consultar_id(venta["id_cliente"]),
                                     ordenTrabajo.tecnicosDeOrden(id_orden), self.autor())
        except Exception as e:
            dialogo(self.ventana, "No se pudo preparar la impresión", str(e))
