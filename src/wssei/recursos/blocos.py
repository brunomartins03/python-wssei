"""Blocos de assinatura e internos: ``/bloco``."""

from __future__ import annotations

from collections.abc import Sequence

from .._params import paginacao, segmento
from ..models import Pagina, Resposta
from ._base import Recurso, obsoleto

Ids = Sequence[int | str]


class _Blocos(Recurso):
    """Operações comuns aos dois tipos de bloco (``tipo`` é o segmento da rota)."""

    _tipo: str

    def _rota(self, sufixo: str) -> str:
        return f"/bloco/{self._tipo}{sufixo}"

    def pesquisar(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        estado: str | Sequence[str] | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Blocos da unidade. ``estado`` aceita um ou mais estados do SEI (ex.: ``"A"``)."""
        params = {"filter": filtro, "id": id, "estado": estado, **paginacao(limite, pagina)}
        return self._listar(self._rota("/pesquisar"), params)

    def excluir(self, blocos: Ids) -> Resposta:
        """Exclui blocos."""
        return self._executar(self._rota("/excluir"), {"blocos": list(blocos)})

    def concluir(self, blocos: Ids) -> Resposta:
        """Conclui blocos."""
        return self._executar(self._rota("/concluir"), {"blocos": list(blocos)})

    def reabrir(self, bloco: int | str) -> Resposta:
        """Reabre um bloco concluído."""
        return self._executar(self._rota(f"/{segmento(bloco)}/reabrir"))

    @obsoleto
    def anotar(self, bloco: int | str, protocolo: int | str, anotacao: str) -> Resposta:
        """Anota um protocolo do bloco (``POST /bloco/{bloco}/anotacao``)."""
        return self._executar(
            f"/bloco/{segmento(bloco)}/anotacao", {"protocolo": protocolo, "anotacao": anotacao}
        )


class BlocosAssinatura(_Blocos):
    """Blocos de assinatura."""

    _tipo = "assinatura"

    def criar(self, descricao: str, *, unidades: Ids | None = None) -> Resposta:
        """Cria um bloco, opcionalmente disponibilizado para ``unidades``."""
        dados = {"descricao": descricao, "unidades": None if unidades is None else list(unidades)}
        return self._executar(self._rota("/criar"), dados)

    def alterar(self, bloco: int | str, descricao: str, *, unidades: Ids | None = None) -> Resposta:
        """Altera descrição e unidades do bloco."""
        dados = {"descricao": descricao, "unidades": None if unidades is None else list(unidades)}
        return self._executar(self._rota(f"/{segmento(bloco)}/alterar"), dados)

    def retornar(self, bloco: int | str) -> Resposta:
        """Devolve à unidade de origem um bloco recebido."""
        return self._executar(self._rota(f"/{segmento(bloco)}/retornar"))

    def disponibilizar(self, bloco: int | str) -> Resposta:
        """Disponibiliza o bloco às unidades."""
        return self._executar(self._rota(f"/{segmento(bloco)}/disponibilizar"))

    def cancelar_disponibilizacao(self, bloco: int | str) -> Resposta:
        """Cancela a disponibilização do bloco."""
        return self._executar(self._rota(f"/{segmento(bloco)}/disponibilizacao/cancelar"))

    def listar_documentos(
        self, bloco: int | str, *, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Documentos do bloco."""
        return self._listar(
            self._rota(f"/{segmento(bloco)}/documentos/listar"), paginacao(limite, pagina)
        )

    def incluir_documentos(self, bloco: int | str, documentos: Ids) -> Resposta:
        """Inclui documentos no bloco."""
        return self._executar(
            self._rota(f"/{segmento(bloco)}/documentos/incluir"), {"documentos": list(documentos)}
        )

    def retirar_documentos(self, bloco: int | str, documentos: Ids) -> Resposta:
        """Retira documentos do bloco."""
        return self._executar(
            self._rota(f"/{segmento(bloco)}/documentos/retirar"), {"documentos": list(documentos)}
        )

    def assinar(
        self,
        bloco: int | str,
        *,
        orgao: int | str,
        cargo: str,
        login: str,
        senha: str,
        usuario: int | str,
    ) -> Resposta:
        """Assina todos os documentos do bloco com as credenciais do assinante."""
        dados = {"orgao": orgao, "cargo": cargo, "login": login, "senha": senha, "usuario": usuario}
        return self._executar(self._rota(f"/{segmento(bloco)}/assinar"), dados)

    def assinar_documentos(
        self,
        documentos: Ids,
        *,
        orgao: int | str,
        cargo: str,
        login: str,
        senha: str,
        usuario: int | str,
    ) -> Resposta:
        """Assina documentos avulsos, sem bloco."""
        dados = {
            "documentos": list(documentos),
            "orgao": orgao,
            "cargo": cargo,
            "login": login,
            "senha": senha,
            "usuario": usuario,
        }
        return self._executar(self._rota("/assinar/documentos"), dados)

    def cadastrar_anotacao(
        self, bloco: int | str, documento: int | str, anotacao: str | None = None
    ) -> Resposta:
        """Anota um documento do bloco."""
        dados = {"bloco": bloco, "documento": documento, "anotacao": anotacao}
        return self._executar(self._rota("/anotacao/cadastrar"), dados)

    def alterar_anotacao(
        self, bloco: int | str, documento: int | str, anotacao: str | None = None
    ) -> Resposta:
        """Altera a anotação de um documento do bloco."""
        dados = {"bloco": bloco, "documento": documento, "anotacao": anotacao}
        return self._executar(self._rota("/anotacao/alterar"), dados)


class BlocosInternos(_Blocos):
    """Blocos internos (de processos)."""

    _tipo = "interno"

    def criar(self, descricao: str) -> Resposta:
        """Cria um bloco interno."""
        return self._executar(self._rota("/criar"), {"descricao": descricao})

    def alterar(self, bloco: int | str, descricao: str) -> Resposta:
        """Altera a descrição do bloco."""
        return self._executar(self._rota(f"/{segmento(bloco)}/alterar"), {"descricao": descricao})

    def listar_processos(
        self, bloco: int | str, *, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Processos do bloco."""
        return self._listar(
            self._rota(f"/{segmento(bloco)}/processos/listar"), paginacao(limite, pagina)
        )

    def incluir_processos(self, bloco: int | str, protocolos: Ids) -> Resposta:
        """Inclui processos no bloco."""
        return self._executar(
            self._rota(f"/{segmento(bloco)}/processos/incluir"), {"protocolos": list(protocolos)}
        )

    def retirar_processos(self, bloco: int | str, protocolos: Ids) -> Resposta:
        """Retira processos do bloco."""
        return self._executar(
            self._rota(f"/{segmento(bloco)}/processos/retirar"), {"protocolos": list(protocolos)}
        )

    def cadastrar_anotacao(
        self, bloco: int | str, protocolo: int | str, anotacao: str | None = None
    ) -> Resposta:
        """Anota um processo do bloco."""
        dados = {"bloco": bloco, "protocolo": protocolo, "anotacao": anotacao}
        return self._executar(self._rota("/anotacao/cadastrar"), dados)

    def alterar_anotacao(
        self, bloco: int | str, protocolo: int | str, anotacao: str | None = None
    ) -> Resposta:
        """Altera a anotação de um processo do bloco."""
        dados = {"bloco": bloco, "protocolo": protocolo, "anotacao": anotacao}
        return self._executar(self._rota("/anotacao/alterar"), dados)
