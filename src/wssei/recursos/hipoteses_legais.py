"""Hipóteses legais: ``/hipoteseLegal``."""

from __future__ import annotations

from .._params import paginacao
from ..models import Pagina
from ._base import Recurso


class HipotesesLegais(Recurso):
    """Hipóteses legais de restrição de acesso."""

    def pesquisar(
        self,
        nivel_acesso: int | str,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Hipóteses aplicáveis ao nível de acesso (``1`` restrito, ``2`` sigiloso)."""
        params = {"nivelAcesso": nivel_acesso, "filter": filtro, "id": id}
        return self._listar("/hipoteseLegal/pesquisar", {**params, **paginacao(limite, pagina)})
