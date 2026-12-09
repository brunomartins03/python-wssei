"""Marcadores: ``/marcador``."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from .._params import paginacao, segmento
from ..models import Pagina, Resposta
from ._base import Recurso


class Marcadores(Recurso):
    """Marcadores da unidade e marcação de processos."""

    def pesquisar(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        ativo: bool | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Marcadores da unidade atual."""
        params = {"filter": filtro, "id": id, "ativo": ativo, **paginacao(limite, pagina)}
        return self._listar("/marcador/pesquisar", params)

    def listar_cores(self) -> Pagina:
        """Cores (ícones) disponíveis para marcadores."""
        return self._listar("/marcador/cores/listar")

    def criar(self, nome: str, id_cor: int | str) -> Resposta:
        """Cria um marcador."""
        return self._executar("/marcador/criar", {"nome": nome, "idCor": id_cor})

    def alterar(self, marcador: int | str, nome: str, id_cor: int | str) -> Resposta:
        """Altera nome e cor de um marcador."""
        return self._executar(
            f"/marcador/{segmento(marcador)}/alterar", {"nome": nome, "idCor": id_cor}
        )

    def excluir(self, marcadores: Sequence[int | str]) -> Resposta:
        """Exclui marcadores."""
        return self._executar("/marcador/excluir", {"marcadores": list(marcadores)})

    def desativar(self, marcadores: Sequence[int | str]) -> Resposta:
        """Desativa marcadores."""
        return self._executar("/marcador/desativar", {"marcadores": list(marcadores)})

    def reativar(self, marcadores: Sequence[int | str]) -> Resposta:
        """Reativa marcadores."""
        return self._executar("/marcador/reativar", {"marcadores": list(marcadores)})

    def marcar_processo(
        self, protocolo: int | str, marcador: int | str, texto: str | None = None
    ) -> Resposta:
        """Aplica um marcador ao processo."""
        return self._executar(
            f"/marcador/processo/{segmento(protocolo)}/marcar",
            {"marcador": marcador, "texto": texto},
        )

    def consultar_processo(self, protocolo: int | str) -> Any:
        """Marcador atual do processo."""
        return self._consultar(f"/marcador/processo/{segmento(protocolo)}/consultar")

    def listar_historico_processo(
        self, protocolo: int | str, *, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Histórico de marcadores do processo."""
        return self._listar(
            f"/marcador/processo/{segmento(protocolo)}/historico/listar",
            paginacao(limite, pagina),
        )
