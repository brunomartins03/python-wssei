"""Observações: ``/observacao``."""

from __future__ import annotations

from ..models import Resposta
from ._base import Recurso


class Observacoes(Recurso):
    """Observações de protocolo."""

    def cadastrar(self, protocolo: int | str, descricao: str, unidade: int | str) -> Resposta:
        """Cadastra uma observação da unidade no protocolo."""
        dados = {"protocolo": protocolo, "descricao": descricao, "unidade": unidade}
        return self._executar("/observacao/", dados)
