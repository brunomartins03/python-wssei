"""Unidades: ``/unidade``."""

from __future__ import annotations

from .._params import paginacao
from ..models import Pagina
from ._base import Recurso


class Unidades(Recurso):
    """Unidades e textos padrão."""

    def pesquisar(
        self, *, filtro: str | None = None, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Unidades cuja sigla contém ``filtro``."""
        return self._listar("/unidade/pesquisar", {"filter": filtro, **paginacao(limite, pagina)})

    def pesquisar_outras(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Unidades, exceto a atual (destinos de envio de processo)."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar("/unidade/outras/pesquisar", params)

    def pesquisar_textos_padrao(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Textos padrão internos da unidade atual."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar("/unidade/textopadrao/interno/pesquisar", params)
