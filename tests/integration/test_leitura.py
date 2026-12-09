"""Testes somente de leitura contra uma instância real; não alteram dados."""

import pytest

from wssei import SEI, paginar

pytestmark = pytest.mark.integration


def test_autenticar(live: SEI) -> None:
    sessao = live.autenticar()
    assert sessao.token
    assert sessao.unidades


def test_versao(live: SEI) -> None:
    assert {"sei", "wssei"} <= live.versao().keys()


def test_orgaos(live: SEI) -> None:
    assert len(live.orgaos.listar()) > 0


def test_unidades(live: SEI) -> None:
    pagina = live.unidades.pesquisar(limite=5)
    assert len(pagina) <= 5


def test_processos(live: SEI) -> None:
    for processo in paginar(live.processos.listar, tamanho=10):
        assert processo
        break


def test_marcadores_cores(live: SEI) -> None:
    assert len(live.marcadores.listar_cores()) > 0
