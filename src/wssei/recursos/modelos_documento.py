"""Modelos de documento (favoritos): ``/protocolomodelo``."""

from __future__ import annotations

from .._params import paginacao
from ..models import Pagina
from ._base import Recurso


class ModelosDocumento(Recurso):
    """Documentos modelo e seus grupos."""

    def listar_grupos(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Grupos de modelos da unidade."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar("/protocolomodelo/grupo/listar", params)

    def listar(
        self,
        *,
        grupo: int | str | None = None,
        tipo_filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Documentos modelo, opcionalmente de um grupo."""
        params = {
            "grupoProtocoloModelo": grupo,
            "tipoFiltro": tipo_filtro,
            "id": id,
            **paginacao(limite, pagina),
        }
        return self._listar("/protocolomodelo/listar", params)
