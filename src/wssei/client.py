"""O cliente :class:`SEI`."""

from __future__ import annotations

import html
from collections.abc import Mapping
from types import TracebackType
from typing import Any

import requests

from ._params import montar
from .exceptions import AutenticacaoError, OperacaoError, erro_http
from .models import Sessao
from .recursos.acompanhamentos_especiais import AcompanhamentosEspeciais
from .recursos.anotacoes import Anotacoes
from .recursos.assinantes import Assinantes
from .recursos.atividades import Atividades
from .recursos.blocos import BlocosAssinatura, BlocosInternos
from .recursos.contatos import Contatos
from .recursos.documentos import Documentos
from .recursos.grupos_acompanhamento import GruposAcompanhamento
from .recursos.hipoteses_legais import HipotesesLegais
from .recursos.marcadores import Marcadores
from .recursos.modelos_documento import ModelosDocumento
from .recursos.observacoes import Observacoes
from .recursos.orgaos import Orgaos
from .recursos.processos import Processos
from .recursos.series import Series
from .recursos.unidades import Unidades
from .recursos.usuarios import Usuarios

CAMINHO_API = "/sei/modulos/wssei/controlador_ws.php/api/v2"


def url_api(url: str) -> str:
    """Completa a URL do SEI até ``.../controlador_ws.php/api/v2``.

    Aceita ``https://host``, ``https://host/sei``, ``.../controlador_ws.php`` ou a URL
    completa da API.
    """
    base = url.rstrip("/")
    if base.endswith("/api/v2"):
        return base
    if base.endswith("/controlador_ws.php"):
        return base + "/api/v2"
    if base.endswith("/sei"):
        return base[: -len("/sei")] + CAMINHO_API
    return base + CAMINHO_API


def _desescapar(valor: Any) -> Any:
    """Desfaz o ``htmlspecialchars`` que o servidor aplica a todo texto da resposta."""
    if isinstance(valor, str):
        return html.unescape(valor)
    if isinstance(valor, list):
        return [_desescapar(item) for item in valor]
    if isinstance(valor, dict):
        return {chave: _desescapar(item) for chave, item in valor.items()}
    return valor


class SEI:
    """Cliente da API REST do mod-wssei (``/api/v2``).

    Com ``usuario`` e ``senha`` o cliente se autentica no primeiro uso e de novo
    quando o token expira (o token do mod-wssei vale até a meia-noite do servidor).
    Também é possível passar um ``token`` já obtido.

    Args:
        url: Endereço do SEI, por exemplo ``https://sei.orgao.gov.br``.
        usuario: Sigla (login) do usuário.
        senha: Senha do usuário.
        orgao: Id do órgão do usuário; se omitido, o servidor usa o órgão do sistema.
        unidade: Id da unidade em que as operações são feitas (cabeçalho ``unidade``).
        token: Token de uma autenticação anterior.
        timeout: Tempo limite de cada requisição, em segundos.
        verify: Verificação TLS, como em ``requests``.
        session: Sessão ``requests`` a reutilizar.
        desescapar_html: Desfaz as entidades HTML (``&amp;``...) que o servidor aplica
            a todo texto das respostas.
    """

    def __init__(
        self,
        url: str,
        usuario: str | None = None,
        senha: str | None = None,
        *,
        orgao: int | str | None = None,
        unidade: int | str | None = None,
        token: str | None = None,
        timeout: float | None = 30,
        verify: bool | str = True,
        session: requests.Session | None = None,
        desescapar_html: bool = True,
    ) -> None:
        self.url_api = url_api(url)
        self.orgao = orgao
        self.unidade = unidade
        self.token = token
        self.sessao: Sessao | None = None
        self.timeout = timeout
        self.desescapar_html = desescapar_html
        self.session = session or requests.Session()
        self.session.verify = verify
        self._usuario = usuario
        self._senha = senha
        self.orgaos = Orgaos(self)
        self.usuarios = Usuarios(self)
        self.unidades = Unidades(self)
        self.anotacoes = Anotacoes(self)
        self.observacoes = Observacoes(self)
        self.blocos_assinatura = BlocosAssinatura(self)
        self.blocos_internos = BlocosInternos(self)
        self.documentos = Documentos(self)
        self.processos = Processos(self)
        self.atividades = Atividades(self)
        self.assinantes = Assinantes(self)
        self.grupos_acompanhamento = GruposAcompanhamento(self)
        self.acompanhamentos_especiais = AcompanhamentosEspeciais(self)
        self.modelos_documento = ModelosDocumento(self)
        self.contatos = Contatos(self)
        self.hipoteses_legais = HipotesesLegais(self)
        self.series = Series(self)
        self.marcadores = Marcadores(self)

    def __repr__(self) -> str:
        return f"SEI({self.url_api!r}, usuario={self._usuario!r})"

    def __enter__(self) -> SEI:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        """Fecha a sessão HTTP."""
        self.session.close()

    @property
    def _tem_credenciais(self) -> bool:
        return self._usuario is not None and self._senha is not None

    def autenticar(self) -> Sessao:
        """Autentica com as credenciais configuradas e guarda o token."""
        if not self._tem_credenciais:
            raise AutenticacaoError("usuario e senha são necessários para autenticar")
        form = {"usuario": self._usuario, "senha": self._senha, "orgao": self.orgao}
        try:
            corpo = self.request("POST", "/autenticar", data=form, autenticado=False)
        except OperacaoError as exc:
            raise AutenticacaoError(exc.mensagem) from exc
        dados = corpo.get("data")
        if not isinstance(dados, dict) or not dados.get("token"):
            raise AutenticacaoError("resposta de autenticação sem token")
        self.sessao = Sessao.de(dados)
        self.token = self.sessao.token
        return self.sessao

    def versao(self) -> dict[str, Any]:
        """Versões do SEI e do mod-wssei: ``{"sei": ..., "wssei": ...}``."""
        dados: dict[str, Any] = self.request("GET", "/versao").get("data") or {}
        return dados

    def parametros_upload(self) -> Any:
        """Parâmetros de upload do SEI (tamanho máximo, extensões permitidas)."""
        return self.request("GET", "/upload/parametros").get("data")

    def _enviar(
        self,
        method: str,
        path: str,
        params: Mapping[str, Any] | None,
        data: Mapping[str, Any] | None,
        files: Any,
        autenticado: bool,
    ) -> requests.Response:
        headers: dict[str, str] = {}
        if autenticado and self.token is not None:
            headers["token"] = self.token
        if self.unidade is not None:
            headers["unidade"] = str(self.unidade)
        return self.session.request(
            method,
            self.url_api + path,
            params=montar(params or {}),
            data=montar(data) if data is not None else None,
            files=files,
            headers=headers,
            timeout=self.timeout,
        )

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        data: Mapping[str, Any] | None = None,
        files: Any = None,
        autenticado: bool = True,
        bruto: bool = False,
    ) -> Any:
        """Envia uma requisição e devolve o envelope JSON (``{sucesso, mensagem, data}``).

        Os valores de ``params`` e ``data`` são codificados (``None`` é descartado,
        ``bool`` vira ``S``/``N``, listas viram CSV, datas viram ``dd/mm/aaaa``).
        Com ``bruto=True`` devolve a :class:`requests.Response`, sem checar o envelope.

        Raises:
            OperacaoError: O servidor respondeu ``{"sucesso": false}``.
            SEIHTTPError: O servidor respondeu com status não 2xx.
        """
        autenticou_agora = False
        if autenticado and self.token is None and self._tem_credenciais:
            self.autenticar()
            autenticou_agora = True
        response = self._enviar(method, path, params, data, files, autenticado)
        if (
            response.status_code == 403
            and autenticado
            and self._tem_credenciais
            and not autenticou_agora
        ):
            self.token = None
            self.autenticar()
            response = self._enviar(method, path, params, data, files, autenticado)
        if not response.ok:
            raise erro_http(response)
        if bruto:
            return response
        return self.envelope(response)

    def envelope(self, response: requests.Response) -> dict[str, Any]:
        """Decodifica o envelope e levanta :class:`OperacaoError` se ``sucesso`` for falso."""
        try:
            corpo: Any = response.json()
        except ValueError:
            # Algumas rotas encerram com ``die(mensagem)`` em vez de JSON.
            raise OperacaoError(response.text.strip() or "resposta vazia") from None
        if self.desescapar_html:
            corpo = _desescapar(corpo)
        if not isinstance(corpo, dict):
            return {"sucesso": True, "data": corpo}
        if corpo.get("sucesso") is False:
            raise OperacaoError(corpo.get("mensagem") or "", corpo.get("exception"), corpo)
        return corpo
