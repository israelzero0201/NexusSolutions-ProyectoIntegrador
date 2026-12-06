"""Pruebas unitarias del Sprint 2: control de órdenes de servicio (HU09).

Cómo correrlas (desde la carpeta del código, donde está main.py):

    python -m pytest tests -v

No necesitan datos en la base: prueban funciones que solo revisan reglas o
hacen cálculos. Cada prueba dice qué regla de negocio de A08 verifica.
"""

from settings.permisos import puede
from models.orden import ordenTrabajo


# ---------------------------------------------------------------------------
# PU-08 y PU-09: datos de la orden (CU-05, ALG-03)
# ---------------------------------------------------------------------------


def test_direccion_se_arma_con_calle_numero_y_colonia():
    """PU-08: la dirección del sitio se guarda completa en direccion_sitio."""
    texto = ordenTrabajo.componer_direccion("Av. Juárez", "120", "Centro")
    assert texto == "Av. Juárez #120, Col. Centro"


def test_desglose_calcula_subtotal_e_iva():
    """PU-09: 2 x $1,000 con IVA = subtotal $2,000, IVA $320 y total $2,320."""
    venta = {
        "monto": 2320,
        "precio_unitario": 1000,
        "cantidad": 2,
        "con_iva": 1,
        "concepto": "Instalación de cámaras",
        "tipo": "instalacion",
    }
    desglose = ordenTrabajo.desglose(venta)
    assert desglose["subtotal"] == 2000
    assert desglose["iva"] == 320


# ---------------------------------------------------------------------------
# PU-10 y PU-11: acciones por rol sobre las órdenes (CU-10, RN-03, RN-13)
# ---------------------------------------------------------------------------


def test_solo_gestion_asigna_tecnicos():
    """PU-10 (RN-03): el ingeniero asigna técnicos y el técnico no."""
    assert puede("asignar_tecnicos", "Ingeniero") is True
    assert puede("asignar_tecnicos", "Tecnico") is False


def test_tecnico_no_edita_toda_la_orden():
    """PU-11 (RN-13): el técnico no hace la edición completa ni cancela."""
    assert puede("editar_ventas", "Tecnico") is False


# ---------------------------------------------------------------------------
# PU-12: flujo de estatus (CU-07, ALG-05, RN-11)
# ---------------------------------------------------------------------------


def test_orden_asignada_puede_pasar_a_en_proceso_o_cancelarse():
    """PU-12 (RN-11): de asignada se puede pasar a en proceso o cancelar."""
    permitidos = ordenTrabajo.statusPermitidos("asignada")
    assert "en_proceso" in permitidos
    assert "cancelada" in permitidos
