"""Atividades (andamentos): ``/atividade``."""

from __future__ import annotations

from .._params import paginacao
from ..models import Pagina, Resposta
from ._base import Recurso


class Atividades(Recurso):
    """Andamentos do processo."""

    def listar(
        self, procedimento: int | str, *, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Andamentos do processo."""
        params = {"procedimento": procedimento, **paginacao(limite, pagina)}
        return self._listar("/atividade/listar", params)

    def lancar_andamento(self, protocolo: int | str, descricao: str) -> Resposta:
        """Lança um andamento livre no processo."""
        return self._executar(
            "/atividade/lancar/andamento/processo",
            {"protocolo": protocolo, "descricao": descricao},
        )
