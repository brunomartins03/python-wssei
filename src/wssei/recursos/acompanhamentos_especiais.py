"""Acompanhamento especial: ``/acompanhamentoespecial``."""

from __future__ import annotations

from .._params import paginacao
from ..models import Pagina
from ._base import Recurso


class AcompanhamentosEspeciais(Recurso):
    """Processos em acompanhamento especial na unidade."""

    def listar(
        self,
        *,
        grupo_acompanhamento: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Acompanhamentos da unidade atual, opcionalmente de um grupo."""
        params = {"grupoAcompanhamento": grupo_acompanhamento, **paginacao(limite, pagina)}
        return self._listar("/acompanhamentoespecial/listar", params)
