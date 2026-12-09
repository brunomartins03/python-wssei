from datetime import date, datetime
from pathlib import Path

import pytest

from wssei._params import codificar, ler_arquivo, montar, segmento


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        (True, "S"),
        (False, "N"),
        (0, "0"),
        (date(2024, 1, 2), "02/01/2024"),
        (datetime(2024, 1, 2, 15, 30), "02/01/2024"),
        ([1, "2", 3], "1,2,3"),
        ((True, False), "S,N"),
        ("A,B", "A,B"),
    ],
)
def test_codificar(valor: object, esperado: str) -> None:
    assert codificar(valor) == esperado


def test_montar_descarta_none() -> None:
    assert montar({"a": None, "b": "", "c": 1}) == {"b": "", "c": "1"}


def test_segmento() -> None:
    assert segmento("99990.000001/2024-01") == "99990.000001%2F2024-01"


def test_ler_arquivo(tmp_path: Path) -> None:
    caminho = tmp_path / "oficio.pdf"
    caminho.write_bytes(b"%PDF")
    assert ler_arquivo(caminho, None) == ("oficio.pdf", b"%PDF")
    assert ler_arquivo(str(caminho), "outro.pdf") == ("outro.pdf", b"%PDF")
    assert ler_arquivo(b"x", None) == ("arquivo", b"x")
