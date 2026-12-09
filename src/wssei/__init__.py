"""Cliente Python não oficial da API REST do SEI (módulo mod-wssei)."""

from .client import SEI
from .exceptions import (
    AutenticacaoError,
    NaoAutorizadoError,
    OperacaoError,
    SEIError,
    SEIHTTPError,
    ServidorError,
    TokenInvalidoError,
)
from .models import Anexo, Pagina, Resposta, Sessao, paginar

__version__ = "0.1.0"  # x-release-please-version

__all__ = [
    "SEI",
    "Anexo",
    "AutenticacaoError",
    "NaoAutorizadoError",
    "OperacaoError",
    "Pagina",
    "Resposta",
    "SEIError",
    "SEIHTTPError",
    "ServidorError",
    "Sessao",
    "TokenInvalidoError",
    "__version__",
    "paginar",
]
