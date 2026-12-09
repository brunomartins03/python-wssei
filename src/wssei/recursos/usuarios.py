"""Usuários: ``/usuario``."""

from __future__ import annotations

from .._params import paginacao
from ..models import Pagina, Resposta
from ._base import Recurso


class Usuarios(Recurso):
    """Usuários e suas unidades."""

    def alterar_unidade(self, unidade: int | str) -> Resposta:
        """Troca a unidade atual no servidor.

        O token não guarda a unidade: para trabalhar em outra unidade, prefira
        ``cliente.unidade = id``, que envia o cabeçalho ``unidade`` em toda requisição.
        """
        return self._executar("/usuario/alterar/unidade", {"unidade": unidade})

    def listar(
        self,
        *,
        unidade: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Usuários da unidade (a atual, se omitida)."""
        return self._listar("/usuario/listar", {"unidade": unidade, **paginacao(limite, pagina)})

    def pesquisar(self, palavra_chave: str, *, orgao: int | str | None = None) -> Pagina:
        """Pesquisa usuários por nome ou sigla."""
        return self._listar("/usuario/pesquisar", {"palavrachave": palavra_chave, "orgao": orgao})

    def unidades(self, usuario: int | str) -> Pagina:
        """Unidades a que o usuário tem acesso."""
        return self._listar("/usuario/unidades", {"usuario": usuario})
