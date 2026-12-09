"""Documentos: ``/documento``."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any
from urllib.parse import unquote

from .._params import Arquivo, ler_arquivo, paginacao, segmento
from ..models import Anexo, Pagina, Resposta
from ._base import Recurso, obsoleto

Ids = Sequence[int | str]

_NOME_ARQUIVO = re.compile(r"filename\*?=(?:UTF-8'')?\"?([^\";]+)\"?", re.IGNORECASE)


def _ids(valor: Ids | None) -> list[int | str] | None:
    return None if valor is None else list(valor)


def _nome_arquivo(disposicao: str) -> str | None:
    encontrado = _NOME_ARQUIVO.search(disposicao)
    return unquote(encontrado.group(1)) if encontrado else None


class Documentos(Recurso):
    """Documentos internos (editor do SEI) e externos (arquivos)."""

    # Consulta

    def listar(
        self, procedimento: int | str, *, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Documentos do processo."""
        return self._listar(
            f"/documento/listar/{segmento(procedimento)}", paginacao(limite, pagina)
        )

    def consultar_interno(self, protocolo: int | str) -> Any:
        """Metadados de um documento interno, pelo id."""
        return self._consultar(f"/documento/interno/consultar/{segmento(protocolo)}")

    def consultar_interno_formatado(self, protocolo_formatado: str) -> Any:
        """Metadados de um documento interno, pelo número SEI (ex.: ``"0001234"``)."""
        return self._consultar(
            f"/documento/interno/formatado/consultar/{segmento(protocolo_formatado)}"
        )

    def consultar_externo(self, protocolo: int | str) -> Any:
        """Metadados de um documento externo."""
        return self._consultar(f"/documento/externo/consultar/{segmento(protocolo)}")

    def visualizar_interno(self, documento: int | str) -> Any:
        """Conteúdo HTML de um documento interno."""
        return self._consultar(f"/documento/{segmento(documento)}/interno/visualizar")

    def baixar_anexo(self, protocolo: int | str) -> Anexo:
        """Conteúdo do documento: HTML para documentos do editor, arquivo para externos."""
        response = self._cliente.request(
            "GET", f"/documento/baixar/anexo/{segmento(protocolo)}", bruto=True
        )
        tipo = response.headers.get("Content-Type", "")
        if tipo.startswith("application/json"):
            dados = self._cliente.envelope(response).get("data") or {}
            return Anexo(html=dados.get("html"), tipo_conteudo="text/html")
        return Anexo(
            conteudo=response.content,
            nome=_nome_arquivo(response.headers.get("Content-Disposition", "")),
            tipo_conteudo=tipo or None,
        )

    def listar_assinaturas(self, documento: int | str) -> Pagina:
        """Assinaturas do documento."""
        return self._listar(f"/documento/listar/assinaturas/{segmento(documento)}")

    def listar_ciencias(self, protocolo: int | str) -> Pagina:
        """Ciências dadas no documento."""
        return self._listar(f"/documento/listar/ciencia/{segmento(protocolo)}")

    def listar_blocos_assinatura(self, documento: int | str) -> Pagina:
        """Blocos de assinatura em que o documento está."""
        return self._listar(f"/documento/{segmento(documento)}/bloco/assinatura/listar")

    def sugestoes_assunto(
        self,
        serie: int | str,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Assuntos sugeridos para o tipo de documento."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar(f"/documento/assunto/sugestao/{segmento(serie)}/listar", params)

    def pesquisar_tipos_conferencia(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Tipos de conferência (cópia autenticada, original...)."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar("/documento/tipoconferencia/pesquisar", params)

    # Escrita

    def criar_externo(
        self,
        procedimento: int | str,
        *,
        id_serie: int | str,
        data_elaboracao: date | str,
        nivel_acesso: int | str,
        anexo: Arquivo,
        nome_anexo: str | None = None,
        grau_sigilo: str | None = None,
        id_hipotese_legal: int | str | None = None,
        numero: str | None = None,
        nome_arvore: str | None = None,
        id_tipo_conferencia: int | str | None = None,
        assuntos: Ids | None = None,
        interessados: Ids | None = None,
        remetente: int | str | None = None,
        destinatarios: Ids | None = None,
        observacao: str | None = None,
        descricao: str | None = None,
        id_unidade_geradora_protocolo: int | str | None = None,
    ) -> Resposta:
        """Inclui um documento externo (upload) no processo.

        ``anexo`` é o arquivo, em bytes ou caminho; ``nivel_acesso`` é ``0`` público,
        ``1`` restrito ou ``2`` sigiloso.
        """
        dados = {
            "idSerie": id_serie,
            "dataElaboracao": data_elaboracao,
            "nivelAcesso": nivel_acesso,
            "grauSigilo": grau_sigilo,
            "idHipoteseLegal": id_hipotese_legal,
            "numero": numero,
            "nomeArvore": nome_arvore,
            "idTipoConferencia": id_tipo_conferencia,
            "assuntos": _ids(assuntos),
            "interessados": _ids(interessados),
            "remetente": remetente,
            "destinatarios": _ids(destinatarios),
            "observacao": observacao,
            "descricao": descricao,
            "idUnidadeGeradoraProtocolo": id_unidade_geradora_protocolo,
        }
        return self._executar(
            f"/documento/{segmento(procedimento)}/externo/criar",
            dados,
            {"anexo": ler_arquivo(anexo, nome_anexo)},
        )

    def alterar_externo(
        self,
        documento: int | str,
        *,
        id_serie: int | str,
        data_elaboracao: date | str,
        nivel_acesso: int | str,
        anexo: Arquivo | None = None,
        nome_anexo: str | None = None,
        grau_sigilo: str | None = None,
        id_hipotese_legal: int | str | None = None,
        numero: str | None = None,
        nome_arvore: str | None = None,
        id_tipo_conferencia: int | str | None = None,
        assuntos: Ids | None = None,
        interessados: Ids | None = None,
        remetente: int | str | None = None,
        destinatarios: Ids | None = None,
        observacao: str | None = None,
        descricao: str | None = None,
    ) -> Resposta:
        """Altera um documento externo; ``anexo`` substitui o arquivo."""
        dados = {
            "idSerie": id_serie,
            "dataElaboracao": data_elaboracao,
            "nivelAcesso": nivel_acesso,
            "grauSigilo": grau_sigilo,
            "idHipoteseLegal": id_hipotese_legal,
            "numero": numero,
            "nomeArvore": nome_arvore,
            "idTipoConferencia": id_tipo_conferencia,
            "assuntos": _ids(assuntos),
            "interessados": _ids(interessados),
            "remetente": remetente,
            "destinatarios": _ids(destinatarios),
            "observacao": observacao,
            "descricao": descricao,
        }
        arquivos = None if anexo is None else {"anexo": ler_arquivo(anexo, nome_anexo)}
        return self._executar(f"/documento/externo/{segmento(documento)}/alterar", dados, arquivos)

    def criar_interno(
        self,
        procedimento: int | str,
        *,
        id_serie: int | str,
        nivel_acesso: int | str,
        grau_sigilo: str | None = None,
        id_hipotese_legal: int | str | None = None,
        descricao: str | None = None,
        observacao: str | None = None,
        assuntos: Ids | None = None,
        interessados: Ids | None = None,
        destinatarios: Ids | None = None,
        id_texto_padrao_interno: int | str | None = None,
        protocolo_documento_modelo: str | None = None,
        id_unidade_geradora_protocolo: int | str | None = None,
    ) -> Resposta:
        """Cria um documento no editor do SEI, opcionalmente a partir de modelo/texto padrão."""
        dados = {
            "idSerie": id_serie,
            "nivelAcesso": nivel_acesso,
            "grauSigilo": grau_sigilo,
            "idHipoteseLegal": id_hipotese_legal,
            "descricao": descricao,
            "observacao": observacao,
            "assuntos": _ids(assuntos),
            "interessados": _ids(interessados),
            "destinatarios": _ids(destinatarios),
            "idTextoPadraoInterno": id_texto_padrao_interno,
            "protocoloDocumentoModelo": protocolo_documento_modelo,
            "idUnidadeGeradoraProtocolo": id_unidade_geradora_protocolo,
        }
        return self._executar(f"/documento/{segmento(procedimento)}/interno/criar", dados)

    def alterar_interno(
        self,
        documento: int | str,
        *,
        nivel_acesso: int | str,
        grau_sigilo: str | None = None,
        id_hipotese_legal: int | str | None = None,
        descricao: str | None = None,
        observacao: str | None = None,
        assuntos: Ids | None = None,
        interessados: Ids | None = None,
        destinatarios: Ids | None = None,
    ) -> Resposta:
        """Altera os metadados de um documento interno."""
        dados = {
            "nivelAcesso": nivel_acesso,
            "grauSigilo": grau_sigilo,
            "idHipoteseLegal": id_hipotese_legal,
            "descricao": descricao,
            "observacao": observacao,
            "assuntos": _ids(assuntos),
            "interessados": _ids(interessados),
            "destinatarios": _ids(destinatarios),
        }
        return self._executar(f"/documento/interno/{segmento(documento)}/alterar", dados)

    def dar_ciencia(self, documento: int | str) -> Resposta:
        """Registra ciência no documento."""
        return self._executar("/documento/ciencia", {"documento": documento})

    def assinar(
        self,
        documento: int | str,
        *,
        orgao: int | str,
        cargo: str,
        login: str,
        senha: str,
        usuario: int | str,
    ) -> Resposta:
        """Assina o documento com as credenciais do assinante."""
        dados = {
            "documento": documento,
            "orgao": orgao,
            "cargo": cargo,
            "login": login,
            "senha": senha,
            "usuario": usuario,
        }
        return self._executar("/documento/assinar", dados)

    # Rotas obsoletas

    @obsoleto
    def assinar_varios(
        self,
        documentos: Ids,
        *,
        orgao: int | str,
        cargo: str,
        login: str,
        senha: str,
        usuario: int | str,
    ) -> Resposta:
        """Assina vários documentos. Prefira ``blocos_assinatura.assinar_documentos``."""
        dados = {
            "arrDocumento": list(documentos),
            "orgao": orgao,
            "cargo": cargo,
            "login": login,
            "senha": senha,
            "usuario": usuario,
        }
        return self._executar("/documento/assinar/bloco", dados)

    @obsoleto
    def link_edicao(self, documento: int | str) -> Any:
        """Link assinado para o editor do SEI: ``{"link": ..., "phpsessid": ...}``."""
        corpo = self._cliente.request(
            "POST", "/documento/linkedicao", data={"id_documento": documento}
        )
        return corpo.get("data", corpo)

    @obsoleto
    def template_tipo(self, id: int | str, procedimento: int | str) -> Any:
        """Campos do formulário de criação para o tipo de documento."""
        return self._consultar("/documento/tipo/template", {"id": id, "procedimento": procedimento})

    @obsoleto
    def pesquisar_tipos(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        favoritos: bool | None = None,
        aplicabilidade: Sequence[str] | None = None,
        limite: int | None = None,
        inicio: int | None = None,
    ) -> Pagina:
        """Tipos de documento. Aqui ``inicio`` é a posição do 1º registro, a partir de 1."""
        params = {
            "filter": filtro,
            "id": id,
            "favoritos": favoritos,
            "aplicabilidade": None if aplicabilidade is None else list(aplicabilidade),
            "limit": limite,
            "start": inicio,
        }
        return self._listar("/documento/tipo/pesquisar", params)

    @obsoleto
    def listar_secoes(self, documento: int | str) -> Any:
        """Seções editáveis do documento."""
        return self._consultar("/documento/secao/listar", {"id": documento})

    @obsoleto
    def alterar_secoes(
        self, documento: int | str, secoes: Sequence[Mapping[str, Any]], versao: int | str
    ) -> Resposta:
        """Altera o conteúdo das seções; ``versao`` é a versão atual do documento."""
        dados = {
            "documento": documento,
            "secoes": json.dumps(list(secoes), ensure_ascii=False),
            "versao": versao,
        }
        return self._executar("/documento/secao/alterar", dados)
