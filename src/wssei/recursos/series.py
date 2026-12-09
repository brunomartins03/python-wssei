"""Tipos de documento (séries): ``/serie``."""

from __future__ import annotations

from .._params import paginacao
from ..models import Pagina
from ._base import Recurso


class Series(Recurso):
    """Tipos de documento."""

    def pesquisar_externos(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Tipos de documento permitidos para documentos externos."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar("/serie/externo/pesquisar", params)
