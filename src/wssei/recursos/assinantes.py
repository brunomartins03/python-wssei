"""Assinantes (cargos/funções): ``/assinante``."""

from __future__ import annotations

from .._params import paginacao
from ..models import Pagina
from ._base import Recurso


class Assinantes(Recurso):
    """Cargos e funções de assinatura."""

    def listar(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Cargos/funções de assinatura da unidade atual."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar("/assinante/listar", params)

    def listar_orgaos(self, *, limite: int | None = None, pagina: int | None = None) -> Pagina:
        """Órgãos, para a escolha do órgão na assinatura."""
        return self._listar("/assinante/orgao", paginacao(limite, pagina))
