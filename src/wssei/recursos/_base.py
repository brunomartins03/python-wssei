"""Infraestrutura comum dos recursos."""

from __future__ import annotations

import warnings
from collections.abc import Callable, Mapping
from functools import wraps
from typing import TYPE_CHECKING, Any, ParamSpec, TypeVar

from ..models import Pagina, Resposta

if TYPE_CHECKING:
    from ..client import SEI

P = ParamSpec("P")
R = TypeVar("R")


def obsoleto(func: Callable[P, R]) -> Callable[P, R]:
    """Emite ``DeprecationWarning``: a rota está marcada ``@Deprecated`` no mod-wssei."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        warnings.warn(
            f"{func.__qualname__} usa uma rota marcada como obsoleta no mod-wssei",
            DeprecationWarning,
            stacklevel=2,
        )
        return func(*args, **kwargs)

    return wrapper


class Recurso:
    """Base dos recursos: guarda o cliente e os atalhos de requisição."""

    def __init__(self, cliente: SEI) -> None:
        self._cliente = cliente

    def _consultar(
        self, caminho: str, params: Mapping[str, Any] | None = None, *, autenticado: bool = True
    ) -> Any:
        """GET que devolve o ``data`` da resposta."""
        return self._cliente.request("GET", caminho, params=params, autenticado=autenticado).get(
            "data"
        )

    def _listar(
        self, caminho: str, params: Mapping[str, Any] | None = None, *, autenticado: bool = True
    ) -> Pagina:
        """GET que devolve uma :class:`Pagina`."""
        return Pagina.de(
            self._cliente.request("GET", caminho, params=params, autenticado=autenticado)
        )

    def _executar(
        self, caminho: str, dados: Mapping[str, Any] | None = None, arquivos: Any = None
    ) -> Resposta:
        """POST que devolve uma :class:`Resposta`."""
        return Resposta.de(self._cliente.request("POST", caminho, data=dados, files=arquivos))
