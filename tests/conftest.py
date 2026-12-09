import os

import pytest

from wssei import SEI

INTEGRATION_ENV = ("SEI_URL", "SEI_USUARIO", "SEI_SENHA")
BASE_URL = "https://sei.teste"
API = BASE_URL + "/sei/modulos/wssei/controlador_ws.php/api/v2"
TOKEN = "token-de-teste"


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    faltando = [nome for nome in INTEGRATION_ENV if not os.environ.get(nome)]
    if not faltando:
        return
    pular = pytest.mark.skip(reason=f"variáveis ausentes: {', '.join(faltando)}")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(pular)


@pytest.fixture
def client() -> SEI:
    """Cliente com token pronto, para que nenhuma autenticação seja feita."""
    return SEI(BASE_URL, token=TOKEN)
