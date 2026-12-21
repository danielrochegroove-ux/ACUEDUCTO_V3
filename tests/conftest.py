import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from acueducto_v3 import diagnostico, panel
from acueducto_v3.contracts.catalogo import cargar_catalogo
from acueducto_v3.contracts.fuentes import cargar_fuentes
from acueducto_v3.ingest import fred


@pytest.fixture(scope="session")
def catalogo():
    return cargar_catalogo()


@pytest.fixture(scope="session")
def fuentes():
    return cargar_fuentes()


@pytest.fixture(scope="session")
def zona(catalogo):
    return ZoneInfo(catalogo["zona_horaria"])


@pytest.fixture(scope="session")
def versiones(catalogo):
    return {codigo: fred.cargar_versiones(codigo, catalogo) for codigo in catalogo["series"]}


@pytest.fixture(scope="session")
def panel_construido(catalogo, fuentes):
    return panel.construir_panel(catalogo, fuentes)


@pytest.fixture(scope="session")
def reglas():
    return diagnostico.cargar_reglas()


@pytest.fixture(scope="session")
def diag(panel_construido, reglas):
    return diagnostico.calcular_diagnostico(panel_construido, reglas)
