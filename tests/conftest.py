"""Aislamiento de estado compartido entre pruebas funcionales."""

import pytest

from homelens import limites


@pytest.fixture(autouse=True)
def aislar_contadores(monkeypatch):
    """Cada prueba usa contadores propios y restaura el estado anterior al finalizar."""
    monkeypatch.setattr(limites, "_llamadas", {})
