import os
from collections.abc import Iterator

import pytest

from wssei import SEI


@pytest.fixture(scope="session")
def live() -> Iterator[SEI]:
    """Cliente autenticado na instância indicada pelas variáveis ``SEI_*``."""
    with SEI(
        os.environ["SEI_URL"],
        os.environ["SEI_USUARIO"],
        os.environ["SEI_SENHA"],
        orgao=os.environ.get("SEI_ORGAO"),
        unidade=os.environ.get("SEI_UNIDADE"),
        verify=os.environ.get("SEI_VERIFY_TLS", "1") != "0",
    ) as client:
        yield client
