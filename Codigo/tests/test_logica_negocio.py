"""Pruebas unitarias de la lógica de negocio de Eclipcom (A13-S1).

Cómo correrlas (desde la carpeta "Codigo V5.1", con el entorno virtual activo):

    pip install pytest
    python -m pytest tests -v

No necesitan datos en la base: prueban funciones que solo revisan reglas o
hacen cálculos. Cada prueba dice qué regla de negocio de A08 verifica.
Si una falla, anoten el error en la sección 7 de la bitácora, corrijan el
código en su rama, hagan commit y vuelvan a correrla (re-prueba).
"""

import datetime

from settings.permisos import normalizar, puede
from models.orden import ordenTrabajo


# ---------------------------------------------------------------------------
# PU-01 a PU-03: permisos por rol (HU01, RN-03), configuraciones/permisos.py
# ---------------------------------------------------------------------------


def test_normalizar_quita_acentos_y_mayusculas():
    """PU-01: el rol se compara igual aunque venga con acento o en mayúsculas."""
    assert normalizar("DUEÑO") == "dueno"
    assert normalizar("Técnico") == "tecnico"


def test_tecnico_no_puede_editar_clientes():
    """PU-02 (RN-03): el técnico no da de alta ni edita clientes."""
    assert puede("editar_clientes", "Tecnico") is False


def test_administrativo_puede_editar_clientes():
    """PU-03 (RN-03): el personal administrativo sí edita clientes."""
    assert puede("editar_clientes", "Administrativo") is True


# ---------------------------------------------------------------------------
# PU-04 a PU-07: órdenes de servicio (HU09), ordenes/ordenes.py
# ---------------------------------------------------------------------------


def test_orden_concluida_ya_no_cambia_de_status():
    """PU-04 (RN-11): Concluida es un status final."""
    assert ordenTrabajo.statusPermitidos("concluida") == ["concluida"]


def test_orden_pendiente_no_pasa_directo_a_en_proceso():
    """PU-05 (RN-11): el flujo es Pendiente, Asignada, En proceso, Concluida."""
    assert "en_proceso" not in ordenTrabajo.statusPermitidos("pendiente")


def test_saldo_es_monto_total_menos_anticipo():
    """PU-06 (RN-16): saldo = monto total - anticipo (caso válido de ALG-03)."""
    venta = {"monto": 12000, "pagos": [{"fecha": "2026-11-05", "monto": 4000}]}
    cuenta = ordenTrabajo.estadoDeCuenta(venta)
    assert cuenta["pagado"] == 4000
    assert cuenta["saldo"] == 8000


def test_folio_tiene_formato_ot_anio_consecutivo():
    """PU-07 (RN-08): el folio de una orden es OT-AAAA-NNNN."""
    fecha = datetime.date(2026, 11, 5)
    assert ordenTrabajo.folio(1, fecha) == "OT-2026-0001"
