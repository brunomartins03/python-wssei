"""Anotações: ``/anotacao``."""

from __future__ import annotations

from ..models import Resposta
from ._base import Recurso


class Anotacoes(Recurso):
    """Anotações de processo."""

    def cadastrar(
        self,
        protocolo: int | str,
        descricao: str,
        *,
        unidade: int | str | None = None,
        usuario: int | str | None = None,
        prioridade: bool | None = None,
    ) -> Resposta:
        """Cadastra (ou substitui) a anotação do processo na unidade."""
        dados = {
            "protocolo": protocolo,
            "descricao": descricao,
            "unidade": unidade,
            "usuario": usuario,
            "prioridade": prioridade,
        }
        return self._executar("/anotacao/", dados)
