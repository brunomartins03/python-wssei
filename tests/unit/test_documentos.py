from datetime import date
from pathlib import Path

import pytest
import responses

from tests.conftest import API
from wssei import SEI, OperacaoError


def _multipart(body: object) -> bytes:
    assert isinstance(body, bytes)
    return body


@responses.activate
def test_criar_externo_envia_multipart(client: SEI, tmp_path: Path) -> None:
    caminho = tmp_path / "oficio.pdf"
    caminho.write_bytes(b"%PDF-1.4")
    responses.post(
        API + "/documento/9/externo/criar",
        json={"sucesso": True, "mensagem": "Documento criado.", "data": {"id": "77"}},
    )

    resposta = client.documentos.criar_externo(
        9,
        id_serie=8,
        data_elaboracao=date(2019, 7, 23),
        nivel_acesso=0,
        anexo=caminho,
        interessados=[1, 2],
        nome_arvore="Ofício",
    )

    assert resposta.dados == {"id": "77"}
    request = responses.calls[0].request
    assert "multipart/form-data" in request.headers["Content-Type"]
    corpo = _multipart(request.body)
    assert b'name="anexo"; filename="oficio.pdf"' in corpo
    assert b"%PDF-1.4" in corpo
    assert b'name="dataElaboracao"\r\n\r\n23/07/2019' in corpo
    assert b'name="interessados"\r\n\r\n1,2' in corpo
    assert 'name="nomeArvore"\r\n\r\nOfício'.encode() in corpo
    assert b'name="numero"' not in corpo


@responses.activate
def test_alterar_externo_com_novo_anexo(client: SEI) -> None:
    responses.post(API + "/documento/externo/7/alterar", json={"sucesso": True})
    client.documentos.alterar_externo(
        7, id_serie=8, data_elaboracao="23/07/2019", nivel_acesso=0, anexo=b"x", nome_anexo="a.txt"
    )
    corpo = _multipart(responses.calls[0].request.body)
    assert b'name="anexo"; filename="a.txt"' in corpo


@responses.activate
def test_baixar_anexo_de_documento_do_editor(client: SEI) -> None:
    responses.get(
        API + "/documento/baixar/anexo/7",
        json={"sucesso": True, "data": {"html": "&lt;p&gt;Of&iacute;cio&lt;/p&gt;"}},
    )
    anexo = client.documentos.baixar_anexo(7)
    assert anexo.html == "<p>Ofício</p>"
    assert anexo.conteudo is None


@responses.activate
def test_baixar_anexo_de_documento_externo(client: SEI) -> None:
    responses.get(
        API + "/documento/baixar/anexo/7",
        body=b"%PDF-1.4",
        content_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="of%C3%ADcio.pdf"'},
    )
    anexo = client.documentos.baixar_anexo(7)
    assert anexo.conteudo == b"%PDF-1.4"
    assert anexo.nome == "ofício.pdf"
    assert anexo.tipo_conteudo == "application/pdf"
    assert anexo.html is None


@responses.activate
def test_baixar_anexo_sem_acesso(client: SEI) -> None:
    responses.get(
        API + "/documento/baixar/anexo/7",
        json={"sucesso": False, "mensagem": "Acesso ao documento 7 não autorizado."},
    )
    with pytest.raises(OperacaoError, match="não autorizado"):
        client.documentos.baixar_anexo(7)
