"""Codificação de valores Python nos parâmetros aceitos pelo mod-wssei."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from os import PathLike
from pathlib import Path
from typing import Any
from urllib.parse import quote

Arquivo = bytes | str | PathLike[str]


def codificar(valor: Any) -> str:
    """Codifica um valor de parâmetro.

    ``bool`` vira ``"S"``/``"N"`` (os sinalizadores ``sin*`` do SEI); ``date`` vira
    ``dd/mm/aaaa`` (um ``datetime`` perde a hora); lista ou tupla vira CSV.
    """
    if isinstance(valor, bool):
        return "S" if valor else "N"
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    if isinstance(valor, (list, tuple)):
        return ",".join(codificar(item) for item in valor)
    return str(valor)


def montar(valores: Mapping[str, Any]) -> dict[str, str]:
    """Codifica os parâmetros, descartando os que valem ``None``."""
    return {chave: codificar(valor) for chave, valor in valores.items() if valor is not None}


def paginacao(limite: int | None, pagina: int | None) -> dict[str, int | None]:
    """``limit``/``start`` do servidor; ``start`` é o número da página, a partir de 0."""
    return {"limit": limite, "start": pagina}


def segmento(valor: object) -> str:
    """Codifica um segmento do caminho da URL."""
    return quote(str(valor), safe="")


def ler_arquivo(arquivo: Arquivo, nome: str | None) -> tuple[str, bytes]:
    """Resolve um arquivo dado como bytes ou caminho em ``(nome, conteúdo)``."""
    if isinstance(arquivo, bytes):
        return nome or "arquivo", arquivo
    caminho = Path(arquivo)
    return nome or caminho.name, caminho.read_bytes()
