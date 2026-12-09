"""Órgãos e contextos: ``/orgao`` e ``/contexto`` (rotas públicas)."""

from __future__ import annotations

from .._params import segmento
from ..models import Pagina
from ._base import Recurso


class Orgaos(Recurso):
    """Órgãos e seus contextos. Não exigem autenticação."""

    def listar(self) -> Pagina:
        """Órgãos disponíveis para login."""
        return self._listar("/orgao/listar", autenticado=False)

    def listar_contextos(self, orgao: int | str) -> Pagina:
        """Contextos do órgão."""
        return self._listar(f"/contexto/listar/{segmento(orgao)}", autenticado=False)
