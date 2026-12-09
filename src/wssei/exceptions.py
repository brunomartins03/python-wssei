"""Exceções levantadas pelo cliente."""

from __future__ import annotations

from http.client import responses
from typing import Any

import requests


class SEIError(Exception):
    """Base de todas as exceções deste pacote."""


class AutenticacaoError(SEIError):
    """A autenticação falhou ou faltam credenciais."""


class OperacaoError(SEIError):
    """O servidor respondeu ``{"sucesso": false}``.

    O mod-wssei devolve erros de negócio com HTTP 200; ``mensagens`` traz todas as
    validações quando há mais de uma.
    """

    def __init__(
        self,
        mensagem: str | list[str],
        excecao: str | None = None,
        resposta: dict[str, Any] | None = None,
    ) -> None:
        self.mensagens = [str(item) for item in mensagem] if isinstance(mensagem, list) else []
        self.mensagem = "; ".join(self.mensagens) if isinstance(mensagem, list) else str(mensagem)
        self.excecao = excecao
        self.resposta = resposta or {}
        super().__init__(self.mensagem)


class SEIHTTPError(SEIError):
    """O servidor respondeu com status HTTP fora da faixa 2xx."""

    def __init__(
        self, status_code: int, mensagem: str, response: requests.Response | None = None
    ) -> None:
        super().__init__(f"HTTP {status_code}: {mensagem}")
        self.status_code = status_code
        self.mensagem = mensagem
        self.response = response


class NaoAutorizadoError(SEIHTTPError):
    """HTTP 401: token ausente, ou módulo inativo/incompatível com a versão do SEI."""


class TokenInvalidoError(SEIHTTPError):
    """HTTP 403: token inválido ou expirado."""


class ServidorError(SEIHTTPError):
    """HTTP 5xx."""


_POR_STATUS: dict[int, type[SEIHTTPError]] = {
    401: NaoAutorizadoError,
    403: TokenInvalidoError,
}


def _mensagem(response: requests.Response) -> str:
    try:
        corpo: Any = response.json()
    except ValueError:
        if "html" in response.headers.get("Content-Type", ""):
            return response.reason or responses.get(response.status_code, "")
        return response.text or response.reason or ""
    if isinstance(corpo, dict) and corpo.get("mensagem"):
        return str(corpo["mensagem"])
    return response.text


def erro_http(response: requests.Response) -> SEIHTTPError:
    """Monta a exceção correspondente a uma resposta não 2xx."""
    status = response.status_code
    cls = _POR_STATUS.get(status)
    if cls is None:
        cls = ServidorError if status >= 500 else SEIHTTPError
    return cls(status, _mensagem(response), response)
