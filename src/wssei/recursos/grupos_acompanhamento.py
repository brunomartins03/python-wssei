"""Grupos de acompanhamento especial: ``/grupoacompanhamento``."""

from __future__ import annotations

from collections.abc import Sequence

from .._params import paginacao, segmento
from ..models import Pagina, Resposta
from ._base import Recurso


class GruposAcompanhamento(Recurso):
    """Grupos de acompanhamento especial da unidade."""

    def listar(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Grupos da unidade atual."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar("/grupoacompanhamento/listar", params)

    def cadastrar(self, nome: str) -> Resposta:
        """Cria um grupo."""
        return self._executar("/grupoacompanhamento/cadastrar", {"nome": nome})

    def alterar(self, grupo: int | str, nome: str) -> Resposta:
        """Renomeia um grupo."""
        return self._executar(f"/grupoacompanhamento/{segmento(grupo)}/alterar", {"nome": nome})

    def excluir(self, grupos: Sequence[int | str]) -> Resposta:
        """Exclui grupos."""
        return self._executar("/grupoacompanhamento/excluir", {"grupos": list(grupos)})
