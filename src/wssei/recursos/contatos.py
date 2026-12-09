"""Contatos: ``/contato``."""

from __future__ import annotations

from .._params import paginacao
from ..models import Pagina, Resposta
from ._base import Recurso


class Contatos(Recurso):
    """Contatos (interessados, remetentes, destinatários)."""

    def pesquisar(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        id_grupo_contato: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Pesquisa contatos por palavras."""
        params = {
            "filter": filtro,
            "id": id,
            "idGrupoContato": id_grupo_contato,
            **paginacao(limite, pagina),
        }
        return self._listar("/contato/pesquisar", params)

    def criar(self, nome: str) -> Resposta:
        """Cria um contato só com o nome."""
        return self._executar("/contato/criar", {"nome": nome})
