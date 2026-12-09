"""Objetos devolvidos pelo cliente."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from typing import Any


def _inteiro(valor: Any) -> int | None:
    """O servidor converte todos os valores em texto; ``"12"`` -> ``12``."""
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def _itens(dados: Any) -> list[Any]:
    """Normaliza o ``data`` de uma listagem numa lista.

    O servidor omite ``data`` quando a lista é vazia, e o PHP serializa arrays de
    chaves não sequenciais como objeto (``{"0": ..., "2": ...}``).
    """
    if dados is None:
        return []
    if isinstance(dados, list):
        return dados
    if isinstance(dados, dict) and dados and all(str(chave).isdigit() for chave in dados):
        return list(dados.values())
    return [dados]


@dataclass(frozen=True)
class Resposta:
    """Resposta de uma operação de escrita."""

    mensagem: str | None
    dados: Any
    bruto: dict[str, Any] = field(repr=False)

    @classmethod
    def de(cls, corpo: dict[str, Any]) -> Resposta:
        """Monta a partir do envelope ``{sucesso, mensagem, data}``."""
        mensagem = corpo.get("mensagem")
        return cls(
            mensagem=None if mensagem is None else str(mensagem),
            dados=corpo.get("data"),
            bruto=corpo,
        )


@dataclass(frozen=True)
class Pagina:
    """Uma página de uma listagem; ``total`` é o total de registros, se informado."""

    itens: list[Any]
    total: int | None
    bruto: dict[str, Any] = field(repr=False)

    @classmethod
    def de(cls, corpo: dict[str, Any]) -> Pagina:
        """Monta a partir do envelope ``{sucesso, data, total}``."""
        return cls(itens=_itens(corpo.get("data")), total=_inteiro(corpo.get("total")), bruto=corpo)

    def __iter__(self) -> Iterator[Any]:
        return iter(self.itens)

    def __len__(self) -> int:
        return len(self.itens)

    def __getitem__(self, indice: int) -> Any:
        return self.itens[indice]


@dataclass(frozen=True)
class Anexo:
    """Conteúdo de um documento.

    Documentos gerados no editor do SEI vêm como ``html``; documentos externos vêm
    como arquivo, em ``conteudo``.
    """

    html: str | None = None
    conteudo: bytes | None = None
    nome: str | None = None
    tipo_conteudo: str | None = None


@dataclass(frozen=True)
class Sessao:
    """Resultado de ``POST /autenticar``."""

    token: str
    id_usuario: str | None
    sigla: str | None
    nome: str | None
    id_unidade_atual: str | None
    unidades: list[dict[str, Any]]
    perfis: Any
    identificador: str | None
    bruto: dict[str, Any] = field(repr=False)

    @classmethod
    def de(cls, dados: dict[str, Any]) -> Sessao:
        """Monta a partir do ``data`` da resposta de autenticação."""
        login = dados.get("loginData") or {}

        def texto(chave: str) -> str | None:
            valor = login.get(chave)
            return None if valor in (None, "") else str(valor)

        return cls(
            token=str(dados["token"]),
            id_usuario=texto("IdUsuario"),
            sigla=texto("sigla"),
            nome=texto("nome"),
            id_unidade_atual=texto("IdUnidadeAtual"),
            unidades=list(dados.get("unidades") or []),
            perfis=dados.get("perfis"),
            identificador=dados.get("identificador"),
            bruto=dados,
        )


def paginar(
    listar: Callable[..., Pagina], /, *args: Any, tamanho: int = 50, **kwargs: Any
) -> Iterator[Any]:
    """Percorre todas as páginas de uma listagem.

    ``listar`` é qualquer método que aceite ``limite`` e ``pagina``::

        for processo in paginar(cliente.processos.listar, tipo="R"):
            ...

    Para ao receber uma página menor que ``tamanho``, ao alcançar ``total`` ou se o
    servidor ignorar a paginação (página maior que ``tamanho``).
    """
    pagina = 0
    lidos = 0
    while True:
        resultado = listar(*args, limite=tamanho, pagina=pagina, **kwargs)
        yield from resultado
        lidos += len(resultado)
        if len(resultado) != tamanho or (resultado.total is not None and lidos >= resultado.total):
            return
        pagina += 1
