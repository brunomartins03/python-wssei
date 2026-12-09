"""Processos: ``/processo``."""

from __future__ import annotations

import json
from collections.abc import Sequence
from datetime import date
from typing import Any, Literal

from .._params import paginacao, segmento
from ..models import Pagina, Resposta
from ._base import Recurso, obsoleto

Ids = Sequence[int | str]


def _csv(valor: Ids | None) -> list[int | str] | None:
    return None if valor is None else list(valor)


class Processos(Recurso):
    """Processos: consulta, tramitação, acompanhamento, atribuição e credenciais."""

    # Consulta

    def consultar(self, protocolo: int | str) -> Any:
        """Dados do processo pelo id."""
        return self._consultar(f"/processo/{segmento(protocolo)}")

    def listar(
        self,
        *,
        tipo: Literal["R", "G"] | None = None,
        apenas_meus: bool | None = None,
        usuario: int | str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Processos abertos na unidade atual (controle de processos).

        ``tipo`` é ``"R"`` (recebidos) ou ``"G"`` (gerados); ``apenas_meus`` limita aos
        atribuídos ao usuário.
        """
        params = {
            "tipo": tipo,
            "apenasMeus": apenas_meus,
            "usuario": usuario,
            "id": id,
            **paginacao(limite, pagina),
        }
        return self._listar("/processo/listar", params)

    def pesquisar(
        self,
        *,
        palavras_chave: str | None = None,
        descricao: str | None = None,
        busca_rapida: str | None = None,
        grupo: int | str | None = None,
        sta_tipo_data: str | None = None,
        data_inicio: date | str | None = None,
        data_fim: date | str | None = None,
        id_unidade_geradora: int | str | None = None,
        id_assunto: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Pesquisa geral de processos (Solr)."""
        params = {
            "palavrasChave": palavras_chave,
            "descricao": descricao,
            "buscaRapida": busca_rapida,
            "grupo": grupo,
            "staTipoData": sta_tipo_data,
            "dataInicio": data_inicio,
            "dataFim": data_fim,
            "idUnidadeGeradora": id_unidade_geradora,
            "idAssunto": id_assunto,
            **paginacao(limite, pagina),
        }
        return self._listar("/processo/pesquisar", params)

    def pesquisar_assuntos(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Assuntos (classificação) por palavras."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar("/processo/assunto/pesquisar", params)

    def sugestoes_assunto(
        self,
        tipo_procedimento: int | str,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Assuntos sugeridos para o tipo de processo."""
        params = {"filter": filtro, "id": id, **paginacao(limite, pagina)}
        return self._listar(
            f"/processo/assunto/sugestao/{segmento(tipo_procedimento)}/listar", params
        )

    def listar_interessados(
        self, protocolo: int | str, *, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Interessados do processo."""
        return self._listar(
            f"/processo/{segmento(protocolo)}/interessados/listar", paginacao(limite, pagina)
        )

    def listar_ciencias(
        self, protocolo: int | str, *, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Ciências dadas no processo."""
        return self._listar(
            f"/processo/{segmento(protocolo)}/ciencia/listar", paginacao(limite, pagina)
        )

    def listar_relacionados(self, protocolo: int | str) -> Pagina:
        """Processos relacionados."""
        return self._listar(f"/processo/{segmento(protocolo)}/relacionamentos")

    def listar_sobrestamentos(
        self, protocolo: int | str, *, unidade: int | str | None = None
    ) -> Pagina:
        """Sobrestamentos do processo na unidade (a atual, se omitida)."""
        return self._listar(
            f"/processo/listar/sobrestamento/{segmento(protocolo)}", {"unidade": unidade}
        )

    def verificar_acesso(self, protocolo: int | str) -> Any:
        """Se o usuário tem acesso ao processo."""
        return self._consultar(f"/processo/verifica/acesso/{segmento(protocolo)}")

    def identificar_acesso(self, protocolo: int | str, senha: str) -> Resposta:
        """Confirma a senha do usuário para abrir um processo sigiloso."""
        return self._executar(
            "/processo/identificacao/acesso", {"protocolo": protocolo, "senha": senha}
        )

    # Criação e alteração

    def criar(
        self,
        tipo_processo: int | str,
        nivel_acesso: int | str,
        *,
        especificacao: str | None = None,
        observacoes: str | None = None,
        hipotese_legal: int | str | None = None,
        grau_sigilo: str | None = None,
        assuntos: Ids | None = None,
        interessados: Ids | None = None,
    ) -> Resposta:
        """Gera um processo; ``assuntos`` e ``interessados`` são ids."""
        dados = {
            "tipoProcesso": tipo_processo,
            "nivelAcesso": nivel_acesso,
            "especificacao": especificacao,
            "observacoes": observacoes,
            "hipoteseLegal": hipotese_legal,
            "grauSigilo": grau_sigilo,
            # Nesta rota o servidor espera JSON ([{"id": ...}]), e não CSV.
            "assuntos": None if assuntos is None else json.dumps([{"id": i} for i in assuntos]),
            "interessados": None
            if interessados is None
            else json.dumps([{"id": i} for i in interessados]),
        }
        return self._executar("/processo/criar", dados)

    def alterar(
        self,
        protocolo: int | str,
        *,
        id_tipo_processo: int | str,
        nivel_acesso: int | str,
        especificacao: str | None = None,
        observacao: str | None = None,
        id_hipotese_legal: int | str | None = None,
        grau_sigilo: str | None = None,
        assuntos: Ids | None = None,
        interessados: Ids | None = None,
    ) -> Resposta:
        """Altera os dados do processo."""
        dados = {
            "idTipoProcesso": id_tipo_processo,
            "nivelAcesso": nivel_acesso,
            "especificacao": especificacao,
            "observacao": observacao,
            "idHipoteseLegal": id_hipotese_legal,
            "grauSigilo": grau_sigilo,
            "assuntos": _csv(assuntos),
            "interessados": _csv(interessados),
        }
        return self._executar(f"/processo/{segmento(protocolo)}/alterar", dados)

    # Tramitação

    def enviar(
        self,
        numero_processo: str,
        unidades_destino: Ids,
        *,
        manter_aberto_unidade: bool | None = None,
        remover_anotacao: bool | None = None,
        enviar_email_notificacao: bool | None = None,
        data_retorno_programado: date | str | None = None,
        dias_retorno_programado: int | None = None,
        dias_uteis_retorno_programado: bool | None = None,
        reabrir: bool | None = None,
    ) -> Resposta:
        """Envia o processo (número formatado) às unidades."""
        dados = {
            "numeroProcesso": numero_processo,
            "unidadesDestino": list(unidades_destino),
            "sinManterAbertoUnidade": manter_aberto_unidade,
            "sinRemoverAnotacao": remover_anotacao,
            "sinEnviarEmailNotificacao": enviar_email_notificacao,
            "dataRetornoProgramado": data_retorno_programado,
            "diasRetornoProgramado": dias_retorno_programado,
            "sinDiasUteisRetornoProgramado": dias_uteis_retorno_programado,
            "sinReabrir": reabrir,
        }
        return self._executar("/processo/enviar", dados)

    def receber(self, procedimento: int | str) -> Resposta:
        """Registra o recebimento do processo na unidade."""
        return self._executar("/processo/receber", {"procedimento": procedimento})

    def concluir(self, numero_processo: str) -> Resposta:
        """Conclui o processo (número formatado) na unidade."""
        return self._executar("/processo/concluir", {"numeroProcesso": numero_processo})

    def reabrir(self, procedimento: int | str) -> Resposta:
        """Reabre o processo na unidade."""
        return self._executar(f"/processo/reabrir/{segmento(procedimento)}")

    def dar_ciencia(self, procedimento: int | str) -> Resposta:
        """Registra ciência no processo."""
        return self._executar(f"/processo/{segmento(procedimento)}/ciencia")

    def sobrestar(
        self, protocolo: int | str, motivo: str, *, protocolo_destino: int | str | None = None
    ) -> Resposta:
        """Sobrestá o processo, opcionalmente vinculado a outro."""
        return self._executar(
            f"/processo/{segmento(protocolo)}/sobrestar/processo",
            {"motivo": motivo, "protocoloDestino": protocolo_destino},
        )

    def cancelar_sobrestamento(self, protocolo: int | str) -> Resposta:
        """Remove o sobrestamento."""
        return self._executar(f"/processo/{segmento(protocolo)}/cancelar/sobrestamento")

    # Atribuição

    def atribuir(self, numero_processo: str, usuario: int | str) -> Resposta:
        """Atribui o processo (número formatado) a um usuário da unidade."""
        return self._executar(
            "/processo/atribuir", {"numeroProcesso": numero_processo, "usuario": usuario}
        )

    def remover_atribuicao(self, protocolo: int | str) -> Resposta:
        """Remove a atribuição."""
        return self._executar(f"/processo/{segmento(protocolo)}/remover/atribuicao")

    def consultar_atribuicao(self, protocolo: int | str) -> Any:
        """Usuário a quem o processo está atribuído."""
        return self._consultar(f"/processo/{segmento(protocolo)}/consultar/atribuicao")

    # Acompanhamento especial

    def acompanhar(
        self, protocolo: int | str, grupo: int | str, observacao: str | None = None
    ) -> Resposta:
        """Inclui o processo em acompanhamento especial."""
        dados = {"protocolo": protocolo, "grupo": grupo, "observacao": observacao}
        return self._executar("/processo/acompanhar", dados)

    def alterar_acompanhamento(
        self, protocolo: int | str, grupo: int | str, observacao: str | None = None
    ) -> Resposta:
        """Altera grupo e observação do acompanhamento."""
        dados = {"protocolo": protocolo, "grupo": grupo, "observacao": observacao}
        return self._executar("/processo/acompanhamento/alterar", dados)

    def consultar_acompanhamento(self, protocolo: int | str) -> Any:
        """Acompanhamento especial do processo na unidade."""
        return self._consultar("/processo/acompanhamento/consultar", {"protocolo": protocolo})

    def excluir_acompanhamento(self, acompanhamento: int | str) -> Resposta:
        """Exclui um acompanhamento especial."""
        return self._executar(f"/processo/acompanhamento/{segmento(acompanhamento)}/excluir")

    def listar_acompanhamentos(
        self, grupo: int | str, *, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Processos acompanhados pela unidade num grupo."""
        params = {"grupo": grupo, **paginacao(limite, pagina)}
        return self._listar("/processo/listar/acompanhamentos", params)

    def listar_meus_acompanhamentos(
        self,
        *,
        grupo: int | str | None = None,
        usuario: int | str | None = None,
        limite: int | None = None,
        pagina: int | None = None,
    ) -> Pagina:
        """Processos acompanhados pelo usuário."""
        params = {"grupo": grupo, "usuario": usuario, **paginacao(limite, pagina)}
        return self._listar("/processo/listar/meus/acompanhamentos", params)

    # Credenciais de acesso (processos sigilosos)

    def conceder_credencial(
        self, procedimento: int | str, unidade: int | str, usuario: int | str
    ) -> Resposta:
        """Concede credencial de acesso a um usuário."""
        return self._executar(
            f"/processo/{segmento(procedimento)}/credenciamento/conceder",
            {"unidade": unidade, "usuario": usuario},
        )

    def renunciar_credencial(self, procedimento: int | str) -> Resposta:
        """Renuncia à própria credencial."""
        return self._executar(f"/processo/{segmento(procedimento)}/credenciamento/renunciar")

    def cassar_credencial(self, procedimento: int | str, atividade: int | str) -> Resposta:
        """Cassa a credencial concedida na atividade."""
        return self._executar(
            f"/processo/{segmento(procedimento)}/credenciamento/cassar", {"atividade": atividade}
        )

    def listar_credenciais(
        self, procedimento: int | str, *, limite: int | None = None, pagina: int | None = None
    ) -> Pagina:
        """Credenciais concedidas no processo."""
        return self._listar(
            f"/processo/{segmento(procedimento)}/credenciamento/listar", paginacao(limite, pagina)
        )

    # Rotas obsoletas

    @obsoleto
    def consultar_formatado(self, protocolo_formatado: str) -> Any:
        """Dados do processo pelo número formatado."""
        return self._consultar("/processo/consultar", {"protocoloFormatado": protocolo_formatado})

    @obsoleto
    def detalhar(self, id: int | str) -> Any:
        """Detalhes do processo pelo id."""
        return self._consultar(f"/processo/consultar/{segmento(id)}")

    @obsoleto
    def listar_unidades(self, protocolo: int | str) -> Pagina:
        """Unidades em que o processo está aberto."""
        return self._listar(f"/processo/listar/unidades/{segmento(protocolo)}")

    @obsoleto
    def listar_tipos(
        self,
        *,
        filtro: str | None = None,
        id: int | str | None = None,
        favoritos: bool | None = None,
        limite: int | None = None,
        inicio: int | None = None,
    ) -> Pagina:
        """Tipos de processo. Aqui ``inicio`` é a posição do 1º registro, a partir de 1."""
        params = {"filter": filtro, "id": id, "favoritos": favoritos, "limit": limite}
        return self._listar("/processo/tipo/listar", {**params, "start": inicio})

    @obsoleto
    def template_tipo(self, id: int | str) -> Any:
        """Campos do formulário de criação para o tipo de processo."""
        return self._consultar("/processo/tipo/template", {"id": id})

    @obsoleto
    def agendar_retorno_programado(
        self,
        atividade_envio: int | str,
        unidade: int | str,
        data_programada: date | str,
        *,
        usuario: int | str | None = None,
    ) -> Resposta:
        """Agenda retorno programado de um envio."""
        dados = {
            "atividadeEnvio": atividade_envio,
            "unidade": unidade,
            "dtProgramada": data_programada,
            "usuario": usuario,
        }
        return self._executar("/processo/agendar/retorno/programado", dados)
