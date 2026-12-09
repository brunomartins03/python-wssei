from typing import Any

import pytest

from wssei import Pagina, Resposta, Sessao, paginar


def test_pagina_converte_total_e_aceita_data_ausente() -> None:
    pagina = Pagina.de({"sucesso": True, "total": "12"})
    assert pagina.itens == []
    assert pagina.total == 12
    assert len(pagina) == 0


def test_pagina_de_objeto_com_chaves_numericas() -> None:
    pagina = Pagina.de({"sucesso": True, "data": {"0": {"id": "1"}, "2": {"id": "3"}}})
    assert [item["id"] for item in pagina] == ["1", "3"]
    assert pagina[1] == {"id": "3"}
    assert pagina.total is None


def test_pagina_de_objeto_unico() -> None:
    assert Pagina.de({"data": {"id": "1"}}).itens == [{"id": "1"}]


def test_resposta() -> None:
    resposta = Resposta.de({"sucesso": True, "mensagem": "ok"})
    assert resposta.mensagem == "ok"
    assert resposta.dados is None


def test_sessao_sem_dados_opcionais() -> None:
    sessao = Sessao.de({"token": "t", "loginData": {"sigla": ""}})
    assert sessao.token == "t"
    assert sessao.sigla is None
    assert sessao.unidades == []


def _listagem(paginas: list[list[int]], total: int | None = None) -> Any:
    chamadas: list[dict[str, Any]] = []

    def listar(*, limite: int, pagina: int, **kwargs: Any) -> Pagina:
        chamadas.append({"limite": limite, "pagina": pagina, **kwargs})
        itens = paginas[pagina] if pagina < len(paginas) else []
        return Pagina(itens=list(itens), total=total, bruto={})

    return listar, chamadas


def test_paginar_para_na_pagina_incompleta() -> None:
    listar, chamadas = _listagem([[1, 2], [3]])
    assert list(paginar(listar, tamanho=2, tipo="R")) == [1, 2, 3]
    assert chamadas == [
        {"limite": 2, "pagina": 0, "tipo": "R"},
        {"limite": 2, "pagina": 1, "tipo": "R"},
    ]


def test_paginar_para_no_total() -> None:
    listar, chamadas = _listagem([[1, 2], [3, 4]], total=4)
    assert list(paginar(listar, tamanho=2)) == [1, 2, 3, 4]
    assert len(chamadas) == 2


@pytest.mark.parametrize("paginas", [[[1, 2, 3]], [[]]])
def test_paginar_para_se_o_servidor_ignora_a_paginacao(paginas: list[list[int]]) -> None:
    listar, chamadas = _listagem(paginas)
    list(paginar(listar, tamanho=2))
    assert len(chamadas) == 1
