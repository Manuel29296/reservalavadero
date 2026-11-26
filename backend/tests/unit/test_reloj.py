"""Base técnica (ADR-007): reloj fijo y conversión de zona. No verifica un AC."""

from datetime import datetime, timezone

import pytest

from app.reloj import ZONA_BOGOTA, RelojFijo, a_bogota, truncar_minuto


def test_reloj_fijo_devuelve_utc():
    reloj = RelojFijo(datetime(2026, 11, 20, 9, 0, tzinfo=ZONA_BOGOTA))
    assert reloj.ahora() == datetime(2026, 11, 20, 14, 0, tzinfo=timezone.utc)


def test_reloj_fijo_rechaza_instante_sin_zona():
    with pytest.raises(ValueError):
        RelojFijo(datetime(2026, 11, 20, 9, 0))


def test_truncar_minuto_y_conversion_a_bogota():
    instante = datetime(2026, 11, 20, 12, 1, 59, 999, tzinfo=timezone.utc)
    assert truncar_minuto(instante) == datetime(2026, 11, 20, 12, 1, tzinfo=timezone.utc)
    assert a_bogota(instante).hour == 7
