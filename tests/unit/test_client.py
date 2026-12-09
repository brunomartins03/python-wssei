from typing import Any
from urllib.parse import parse_qs

import pytest
import responses

from tests.conftest import API, BASE_URL, TOKEN
from wssei import (
    SEI,
    AutenticacaoError,
    NaoAutorizadoError,
    OperacaoError,
    SEIHTTPError,
    ServidorError,
    TokenInvalidoError,
)
from wssei.client import url_api

LOGIN = {
    "sucesso": True,
    "data": {
        "token": "novo",
        "loginData": {
            "IdUsuario": "100000001",
            "sigla": "ana",
            "nome": "Ana",
            "IdUnidadeAtual": 110,
        },
        "unidades": [{"id": "110", "sigla": "TESTE", "descricao": "Unidade de Teste"}],
        "perfis": [],
        "identificador": "ana/ORG",
    },
}


def _form(call: Any) -> dict[str, str]:
    corpo = call.request.body
    texto = corpo if isinstance(corpo, str) else corpo.decode()
    return {chave: valores[0] for chave, valores in parse_qs(texto).items()}


@pytest.mark.parametrize(
    "url",
    [
        "https://sei.teste",
        "https://sei.teste/",
        "https://sei.teste/sei",
        "https://sei.teste/sei/modulos/wssei/controlador_ws.php",
        "https://sei.teste/sei/modulos/wssei/controlador_ws.php/api/v2/",
    ],
)
def test_url_api(url: str) -> None:
    assert url_api(url) == API


@responses.activate
def test_autentica_no_primeiro_uso() -> None:
    responses.post(API + "/autenticar", json=LOGIN)
    responses.get(
        API + "/versao", json={"sucesso": True, "data": {"sei": "5.0.0", "wssei": "3.0.6"}}
    )
    client = SEI(BASE_URL, "ana", "s", orgao=0)

    assert client.versao() == {"sei": "5.0.0", "wssei": "3.0.6"}

    login, versao = responses.calls
    assert _form(login) == {"usuario": "ana", "senha": "s", "orgao": "0"}
    assert "token" not in login.request.headers
    assert versao.request.headers["token"] == "novo"
    assert client.sessao is not None
    assert client.sessao.id_usuario == "100000001"
    assert client.sessao.id_unidade_atual == "110"
    assert client.sessao.unidades[0]["sigla"] == "TESTE"


@responses.activate
def test_autenticacao_recusada() -> None:
    responses.post(
        API + "/autenticar",
        json={"sucesso": False, "mensagem": "Usuário ou senha inválido!", "exception": None},
    )
    with pytest.raises(AutenticacaoError, match="senha inválido"):
        SEI(BASE_URL, "ana", "errada").autenticar()


def test_autenticar_sem_credenciais() -> None:
    with pytest.raises(AutenticacaoError):
        SEI(BASE_URL).autenticar()


@responses.activate
def test_token_expirado_reautentica_uma_vez() -> None:
    responses.get(
        API + "/versao", status=403, json={"sucesso": False, "mensagem": "Token inválido!"}
    )
    responses.get(API + "/versao", json={"sucesso": True, "data": {"sei": "5"}})
    responses.post(API + "/autenticar", json=LOGIN)
    client = SEI(BASE_URL, "ana", "s", token="velho")

    assert client.versao() == {"sei": "5"}

    primeira, login, segunda = responses.calls
    assert primeira.request.headers["token"] == "velho"
    assert login.request.url == API + "/autenticar"
    assert segunda.request.headers["token"] == "novo"


@responses.activate
def test_403_logo_apos_autenticar_nao_repete() -> None:
    responses.post(API + "/autenticar", json=LOGIN)
    responses.get(
        API + "/versao", status=403, json={"sucesso": False, "mensagem": "Token inválido!"}
    )
    with pytest.raises(TokenInvalidoError, match="Token inválido"):
        SEI(BASE_URL, "ana", "s").versao()
    assert len(responses.calls) == 2


@responses.activate
def test_403_sem_credenciais(client: SEI) -> None:
    responses.get(
        API + "/versao", status=403, json={"sucesso": False, "mensagem": "Token inválido!"}
    )
    with pytest.raises(TokenInvalidoError) as info:
        client.versao()
    assert info.value.status_code == 403
    assert len(responses.calls) == 1


@responses.activate
def test_401(client: SEI) -> None:
    responses.get(
        API + "/versao", status=401, json={"sucesso": False, "mensagem": "Módulo inativo."}
    )
    with pytest.raises(NaoAutorizadoError, match="Módulo inativo"):
        client.versao()


@responses.activate
def test_500_html_usa_a_frase_do_status(client: SEI) -> None:
    responses.get(API + "/versao", status=500, body="<html>erro</html>", content_type="text/html")
    with pytest.raises(ServidorError, match="Internal Server Error"):
        client.versao()


@responses.activate
def test_404_vira_seihttperror(client: SEI) -> None:
    responses.get(API + "/versao", status=404, body="Not found")
    with pytest.raises(SEIHTTPError) as info:
        client.versao()
    assert type(info.value) is SEIHTTPError
    assert info.value.mensagem == "Not found"


@responses.activate
def test_sucesso_falso_com_http_200(client: SEI) -> None:
    corpo = {"sucesso": False, "mensagem": "Processo não encontrado.", "exception": "trace"}
    responses.get(API + "/processo/9", json=corpo)
    with pytest.raises(OperacaoError) as info:
        client.processos.consultar(9)
    assert info.value.mensagem == "Processo não encontrado."
    assert info.value.excecao == "trace"
    assert info.value.resposta == corpo


@responses.activate
def test_sucesso_falso_com_varias_validacoes(client: SEI) -> None:
    responses.get(API + "/processo/9", json={"sucesso": False, "mensagem": ["Um.", "Dois."]})
    with pytest.raises(OperacaoError) as info:
        client.processos.consultar(9)
    assert info.value.mensagens == ["Um.", "Dois."]
    assert str(info.value) == "Um.; Dois."


@responses.activate
def test_resposta_que_nao_e_json(client: SEI) -> None:
    responses.post(API + "/documento/linkedicao", body="Documento não encontrado")
    with pytest.warns(DeprecationWarning), pytest.raises(OperacaoError, match="não encontrado"):
        client.documentos.link_edicao(7)


@responses.activate
def test_desfaz_entidades_html(client: SEI) -> None:
    responses.get(
        API + "/processo/9",
        json={"sucesso": True, "data": {"especificacao": "A &amp; B &lt;x&gt; &#039;y&#039;"}},
    )
    assert client.processos.consultar(9) == {"especificacao": "A & B <x> 'y'"}


@responses.activate
def test_mantem_entidades_html_se_pedido() -> None:
    responses.get(API + "/processo/9", json={"sucesso": True, "data": {"e": "A &amp; B"}})
    client = SEI(BASE_URL, token=TOKEN, desescapar_html=False)
    assert client.processos.consultar(9) == {"e": "A &amp; B"}


@responses.activate
def test_envia_o_cabecalho_unidade(client: SEI) -> None:
    responses.get(API + "/versao", json={"sucesso": True, "data": {}})
    client.unidade = 110
    client.versao()
    assert responses.calls[0].request.headers["unidade"] == "110"


@responses.activate
def test_resposta_de_acao(client: SEI) -> None:
    responses.post(
        API + "/bloco/interno/criar",
        json={"sucesso": True, "mensagem": "Bloco cadastrado.", "data": {"id": "12"}},
    )
    resposta = client.blocos_internos.criar("d")
    assert resposta.mensagem == "Bloco cadastrado."
    assert resposta.dados == {"id": "12"}


def test_contexto_fecha_a_sessao() -> None:
    with SEI(BASE_URL) as client:
        assert repr(client) == f"SEI({API!r}, usuario=None)"
