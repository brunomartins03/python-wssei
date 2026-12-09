"""Cada método público monta a requisição esperada (método, caminho, parâmetros)."""

import warnings
from datetime import date
from typing import Any, NamedTuple
from urllib.parse import parse_qs, urlsplit

import pytest
import responses

from tests.conftest import API, TOKEN
from wssei import SEI


class Caso(NamedTuple):
    nome: str
    args: tuple[Any, ...]
    kwargs: dict[str, Any]
    http: str
    caminho: str
    campos: dict[str, str]
    obsoleto: bool = False


ASSINANTE = {"orgao": 0, "cargo": "Analista", "login": "ana", "senha": "s", "usuario": 5}
ASSINANTE_FORM = {"orgao": "0", "cargo": "Analista", "login": "ana", "senha": "s", "usuario": "5"}

CASOS = [
    # cliente
    Caso("versao", (), {}, "GET", "/versao", {}),
    Caso("parametros_upload", (), {}, "GET", "/upload/parametros", {}),
    # orgaos / contexto
    Caso("orgaos.listar", (), {}, "GET", "/orgao/listar", {}),
    Caso("orgaos.listar_contextos", (1,), {}, "GET", "/contexto/listar/1", {}),
    # usuarios
    Caso(
        "usuarios.alterar_unidade",
        (110,),
        {},
        "POST",
        "/usuario/alterar/unidade",
        {"unidade": "110"},
    ),
    Caso(
        "usuarios.listar",
        (),
        {"unidade": 110, "limite": 10, "pagina": 0},
        "GET",
        "/usuario/listar",
        {"unidade": "110", "limit": "10", "start": "0"},
    ),
    Caso(
        "usuarios.pesquisar",
        ("ana",),
        {"orgao": 0},
        "GET",
        "/usuario/pesquisar",
        {"palavrachave": "ana", "orgao": "0"},
    ),
    Caso("usuarios.unidades", (5,), {}, "GET", "/usuario/unidades", {"usuario": "5"}),
    # unidades
    Caso(
        "unidades.pesquisar",
        (),
        {"filtro": "TESTE", "limite": 5, "pagina": 1},
        "GET",
        "/unidade/pesquisar",
        {"filter": "TESTE", "limit": "5", "start": "1"},
    ),
    Caso(
        "unidades.pesquisar_outras",
        (),
        {"filtro": "x", "id": 3},
        "GET",
        "/unidade/outras/pesquisar",
        {"filter": "x", "id": "3"},
    ),
    Caso(
        "unidades.pesquisar_textos_padrao",
        (),
        {"id": 2},
        "GET",
        "/unidade/textopadrao/interno/pesquisar",
        {"id": "2"},
    ),
    # anotacao / observacao
    Caso(
        "anotacoes.cadastrar",
        (10, "nota"),
        {"unidade": 1, "usuario": 2, "prioridade": True},
        "POST",
        "/anotacao/",
        {"protocolo": "10", "descricao": "nota", "unidade": "1", "usuario": "2", "prioridade": "S"},
    ),
    Caso(
        "observacoes.cadastrar",
        (10, "obs", 1),
        {},
        "POST",
        "/observacao/",
        {"protocolo": "10", "descricao": "obs", "unidade": "1"},
    ),
    # blocos de assinatura
    Caso(
        "blocos_assinatura.pesquisar",
        (),
        {"filtro": "b", "estado": ["A", "D"], "limite": 5},
        "GET",
        "/bloco/assinatura/pesquisar",
        {"filter": "b", "estado": "A,D", "limit": "5"},
    ),
    Caso(
        "blocos_assinatura.criar",
        ("desc",),
        {"unidades": [1, 2]},
        "POST",
        "/bloco/assinatura/criar",
        {"descricao": "desc", "unidades": "1,2"},
    ),
    Caso(
        "blocos_assinatura.alterar",
        (3, "desc"),
        {},
        "POST",
        "/bloco/assinatura/3/alterar",
        {"descricao": "desc"},
    ),
    Caso(
        "blocos_assinatura.excluir",
        ([1, 2],),
        {},
        "POST",
        "/bloco/assinatura/excluir",
        {"blocos": "1,2"},
    ),
    Caso(
        "blocos_assinatura.concluir",
        ([1],),
        {},
        "POST",
        "/bloco/assinatura/concluir",
        {"blocos": "1"},
    ),
    Caso("blocos_assinatura.reabrir", (3,), {}, "POST", "/bloco/assinatura/3/reabrir", {}),
    Caso("blocos_assinatura.retornar", (3,), {}, "POST", "/bloco/assinatura/3/retornar", {}),
    Caso(
        "blocos_assinatura.disponibilizar",
        (3,),
        {},
        "POST",
        "/bloco/assinatura/3/disponibilizar",
        {},
    ),
    Caso(
        "blocos_assinatura.cancelar_disponibilizacao",
        (3,),
        {},
        "POST",
        "/bloco/assinatura/3/disponibilizacao/cancelar",
        {},
    ),
    Caso(
        "blocos_assinatura.listar_documentos",
        (3,),
        {"limite": 10, "pagina": 0},
        "GET",
        "/bloco/assinatura/3/documentos/listar",
        {"limit": "10", "start": "0"},
    ),
    Caso(
        "blocos_assinatura.incluir_documentos",
        (3, [7, 8]),
        {},
        "POST",
        "/bloco/assinatura/3/documentos/incluir",
        {"documentos": "7,8"},
    ),
    Caso(
        "blocos_assinatura.retirar_documentos",
        (3, [7]),
        {},
        "POST",
        "/bloco/assinatura/3/documentos/retirar",
        {"documentos": "7"},
    ),
    Caso(
        "blocos_assinatura.assinar",
        (3,),
        ASSINANTE,
        "POST",
        "/bloco/assinatura/3/assinar",
        ASSINANTE_FORM,
    ),
    Caso(
        "blocos_assinatura.assinar_documentos",
        ([7, 8],),
        ASSINANTE,
        "POST",
        "/bloco/assinatura/assinar/documentos",
        {"documentos": "7,8", **ASSINANTE_FORM},
    ),
    Caso(
        "blocos_assinatura.cadastrar_anotacao",
        (3, 7, "a"),
        {},
        "POST",
        "/bloco/assinatura/anotacao/cadastrar",
        {"bloco": "3", "documento": "7", "anotacao": "a"},
    ),
    Caso(
        "blocos_assinatura.alterar_anotacao",
        (3, 7, "a"),
        {},
        "POST",
        "/bloco/assinatura/anotacao/alterar",
        {"bloco": "3", "documento": "7", "anotacao": "a"},
    ),
    Caso(
        "blocos_assinatura.anotar",
        (3, 7, "a"),
        {},
        "POST",
        "/bloco/3/anotacao",
        {"protocolo": "7", "anotacao": "a"},
        obsoleto=True,
    ),
    # blocos internos
    Caso(
        "blocos_internos.pesquisar", (), {"id": 4}, "GET", "/bloco/interno/pesquisar", {"id": "4"}
    ),
    Caso("blocos_internos.criar", ("d",), {}, "POST", "/bloco/interno/criar", {"descricao": "d"}),
    Caso(
        "blocos_internos.alterar",
        (4, "d"),
        {},
        "POST",
        "/bloco/interno/4/alterar",
        {"descricao": "d"},
    ),
    Caso("blocos_internos.excluir", ([4],), {}, "POST", "/bloco/interno/excluir", {"blocos": "4"}),
    Caso(
        "blocos_internos.concluir", ([4],), {}, "POST", "/bloco/interno/concluir", {"blocos": "4"}
    ),
    Caso("blocos_internos.reabrir", (4,), {}, "POST", "/bloco/interno/4/reabrir", {}),
    Caso(
        "blocos_internos.listar_processos", (4,), {}, "GET", "/bloco/interno/4/processos/listar", {}
    ),
    Caso(
        "blocos_internos.incluir_processos",
        (4, [9]),
        {},
        "POST",
        "/bloco/interno/4/processos/incluir",
        {"protocolos": "9"},
    ),
    Caso(
        "blocos_internos.retirar_processos",
        (4, [9]),
        {},
        "POST",
        "/bloco/interno/4/processos/retirar",
        {"protocolos": "9"},
    ),
    Caso(
        "blocos_internos.cadastrar_anotacao",
        (4, 9, "a"),
        {},
        "POST",
        "/bloco/interno/anotacao/cadastrar",
        {"bloco": "4", "protocolo": "9", "anotacao": "a"},
    ),
    Caso(
        "blocos_internos.alterar_anotacao",
        (4, 9),
        {},
        "POST",
        "/bloco/interno/anotacao/alterar",
        {"bloco": "4", "protocolo": "9"},
    ),
    # documentos
    Caso(
        "documentos.listar",
        (9,),
        {"limite": 5, "pagina": 2},
        "GET",
        "/documento/listar/9",
        {"limit": "5", "start": "2"},
    ),
    Caso("documentos.consultar_interno", (7,), {}, "GET", "/documento/interno/consultar/7", {}),
    Caso(
        "documentos.consultar_interno_formatado",
        ("0001234",),
        {},
        "GET",
        "/documento/interno/formatado/consultar/0001234",
        {},
    ),
    Caso("documentos.consultar_externo", (7,), {}, "GET", "/documento/externo/consultar/7", {}),
    Caso("documentos.visualizar_interno", (7,), {}, "GET", "/documento/7/interno/visualizar", {}),
    Caso("documentos.listar_assinaturas", (7,), {}, "GET", "/documento/listar/assinaturas/7", {}),
    Caso("documentos.listar_ciencias", (7,), {}, "GET", "/documento/listar/ciencia/7", {}),
    Caso(
        "documentos.listar_blocos_assinatura",
        (7,),
        {},
        "GET",
        "/documento/7/bloco/assinatura/listar",
        {},
    ),
    Caso(
        "documentos.sugestoes_assunto",
        (12,),
        {"filtro": "a"},
        "GET",
        "/documento/assunto/sugestao/12/listar",
        {"filter": "a"},
    ),
    Caso(
        "documentos.pesquisar_tipos_conferencia",
        (),
        {"filtro": "c"},
        "GET",
        "/documento/tipoconferencia/pesquisar",
        {"filter": "c"},
    ),
    Caso(
        "documentos.criar_interno",
        (9,),
        {
            "id_serie": 12,
            "nivel_acesso": 0,
            "descricao": "d",
            "interessados": [1, 2],
            "id_texto_padrao_interno": 3,
        },
        "POST",
        "/documento/9/interno/criar",
        {
            "idSerie": "12",
            "nivelAcesso": "0",
            "descricao": "d",
            "interessados": "1,2",
            "idTextoPadraoInterno": "3",
        },
    ),
    Caso(
        "documentos.alterar_interno",
        (7,),
        {"nivel_acesso": 1, "id_hipotese_legal": 2, "assuntos": [5]},
        "POST",
        "/documento/interno/7/alterar",
        {"nivelAcesso": "1", "idHipoteseLegal": "2", "assuntos": "5"},
    ),
    Caso(
        "documentos.alterar_externo",
        (7,),
        {"id_serie": 8, "data_elaboracao": date(2019, 7, 23), "nivel_acesso": 0},
        "POST",
        "/documento/externo/7/alterar",
        {"idSerie": "8", "dataElaboracao": "23/07/2019", "nivelAcesso": "0"},
    ),
    Caso("documentos.dar_ciencia", (7,), {}, "POST", "/documento/ciencia", {"documento": "7"}),
    Caso(
        "documentos.assinar",
        (7,),
        ASSINANTE,
        "POST",
        "/documento/assinar",
        {"documento": "7", **ASSINANTE_FORM},
    ),
    Caso(
        "documentos.assinar_varios",
        ([7, 8],),
        ASSINANTE,
        "POST",
        "/documento/assinar/bloco",
        {"arrDocumento": "7,8", **ASSINANTE_FORM},
        obsoleto=True,
    ),
    Caso(
        "documentos.link_edicao",
        (7,),
        {},
        "POST",
        "/documento/linkedicao",
        {"id_documento": "7"},
        obsoleto=True,
    ),
    Caso(
        "documentos.template_tipo",
        (12, 9),
        {},
        "GET",
        "/documento/tipo/template",
        {"id": "12", "procedimento": "9"},
        obsoleto=True,
    ),
    Caso(
        "documentos.pesquisar_tipos",
        (),
        {"filtro": "o", "favoritos": True, "aplicabilidade": ["I", "E"], "limite": 10, "inicio": 1},
        "GET",
        "/documento/tipo/pesquisar",
        {"filter": "o", "favoritos": "S", "aplicabilidade": "I,E", "limit": "10", "start": "1"},
        obsoleto=True,
    ),
    Caso(
        "documentos.listar_secoes",
        (7,),
        {},
        "GET",
        "/documento/secao/listar",
        {"id": "7"},
        obsoleto=True,
    ),
    Caso(
        "documentos.alterar_secoes",
        (7, [{"id": 1, "conteudo": "<p>á</p>"}], 3),
        {},
        "POST",
        "/documento/secao/alterar",
        {"documento": "7", "secoes": '[{"id": 1, "conteudo": "<p>á</p>"}]', "versao": "3"},
        obsoleto=True,
    ),
    # processos
    Caso("processos.consultar", (9,), {}, "GET", "/processo/9", {}),
    Caso(
        "processos.listar",
        (),
        {"tipo": "R", "apenas_meus": False, "usuario": 5, "limite": 10, "pagina": 0},
        "GET",
        "/processo/listar",
        {"tipo": "R", "apenasMeus": "N", "usuario": "5", "limit": "10", "start": "0"},
    ),
    Caso(
        "processos.pesquisar",
        (),
        {
            "palavras_chave": "x",
            "data_inicio": date(2024, 1, 2),
            "data_fim": "31/01/2024",
            "id_assunto": 3,
        },
        "GET",
        "/processo/pesquisar",
        {
            "palavrasChave": "x",
            "dataInicio": "02/01/2024",
            "dataFim": "31/01/2024",
            "idAssunto": "3",
        },
    ),
    Caso(
        "processos.pesquisar_assuntos",
        (),
        {"filtro": "a"},
        "GET",
        "/processo/assunto/pesquisar",
        {"filter": "a"},
    ),
    Caso(
        "processos.sugestoes_assunto",
        (100,),
        {"id": 1},
        "GET",
        "/processo/assunto/sugestao/100/listar",
        {"id": "1"},
    ),
    Caso(
        "processos.listar_interessados",
        (9,),
        {"limite": 5},
        "GET",
        "/processo/9/interessados/listar",
        {"limit": "5"},
    ),
    Caso("processos.listar_ciencias", (9,), {}, "GET", "/processo/9/ciencia/listar", {}),
    Caso("processos.listar_relacionados", (9,), {}, "GET", "/processo/9/relacionamentos", {}),
    Caso(
        "processos.listar_sobrestamentos",
        (9,),
        {"unidade": 1},
        "GET",
        "/processo/listar/sobrestamento/9",
        {"unidade": "1"},
    ),
    Caso("processos.verificar_acesso", (9,), {}, "GET", "/processo/verifica/acesso/9", {}),
    Caso(
        "processos.identificar_acesso",
        (9, "s"),
        {},
        "POST",
        "/processo/identificacao/acesso",
        {"protocolo": "9", "senha": "s"},
    ),
    Caso(
        "processos.criar",
        (100, 0),
        {"especificacao": "e", "assuntos": [79], "interessados": [1]},
        "POST",
        "/processo/criar",
        {
            "tipoProcesso": "100",
            "nivelAcesso": "0",
            "especificacao": "e",
            "assuntos": '[{"id": 79}]',
            "interessados": '[{"id": 1}]',
        },
    ),
    Caso(
        "processos.alterar",
        (9,),
        {"id_tipo_processo": 100, "nivel_acesso": 0, "interessados": [1, 2]},
        "POST",
        "/processo/9/alterar",
        {"idTipoProcesso": "100", "nivelAcesso": "0", "interessados": "1,2"},
    ),
    Caso(
        "processos.enviar",
        ("99990.000001/2024-01", [110, 111]),
        {"manter_aberto_unidade": True, "data_retorno_programado": date(2024, 2, 1)},
        "POST",
        "/processo/enviar",
        {
            "numeroProcesso": "99990.000001/2024-01",
            "unidadesDestino": "110,111",
            "sinManterAbertoUnidade": "S",
            "dataRetornoProgramado": "01/02/2024",
        },
    ),
    Caso("processos.receber", (9,), {}, "POST", "/processo/receber", {"procedimento": "9"}),
    Caso("processos.concluir", ("n",), {}, "POST", "/processo/concluir", {"numeroProcesso": "n"}),
    Caso("processos.reabrir", (9,), {}, "POST", "/processo/reabrir/9", {}),
    Caso("processos.dar_ciencia", (9,), {}, "POST", "/processo/9/ciencia", {}),
    Caso(
        "processos.sobrestar",
        (9, "motivo"),
        {"protocolo_destino": 8},
        "POST",
        "/processo/9/sobrestar/processo",
        {"motivo": "motivo", "protocoloDestino": "8"},
    ),
    Caso(
        "processos.cancelar_sobrestamento",
        (9,),
        {},
        "POST",
        "/processo/9/cancelar/sobrestamento",
        {},
    ),
    Caso(
        "processos.atribuir",
        ("n", 5),
        {},
        "POST",
        "/processo/atribuir",
        {"numeroProcesso": "n", "usuario": "5"},
    ),
    Caso("processos.remover_atribuicao", (9,), {}, "POST", "/processo/9/remover/atribuicao", {}),
    Caso("processos.consultar_atribuicao", (9,), {}, "GET", "/processo/9/consultar/atribuicao", {}),
    Caso(
        "processos.acompanhar",
        (9, 2, "obs"),
        {},
        "POST",
        "/processo/acompanhar",
        {"protocolo": "9", "grupo": "2", "observacao": "obs"},
    ),
    Caso(
        "processos.alterar_acompanhamento",
        (9, 2),
        {},
        "POST",
        "/processo/acompanhamento/alterar",
        {"protocolo": "9", "grupo": "2"},
    ),
    Caso(
        "processos.consultar_acompanhamento",
        (9,),
        {},
        "GET",
        "/processo/acompanhamento/consultar",
        {"protocolo": "9"},
    ),
    Caso(
        "processos.excluir_acompanhamento",
        (4,),
        {},
        "POST",
        "/processo/acompanhamento/4/excluir",
        {},
    ),
    Caso(
        "processos.listar_acompanhamentos",
        (2,),
        {"limite": 5},
        "GET",
        "/processo/listar/acompanhamentos",
        {"grupo": "2", "limit": "5"},
    ),
    Caso(
        "processos.listar_meus_acompanhamentos",
        (),
        {"usuario": 5},
        "GET",
        "/processo/listar/meus/acompanhamentos",
        {"usuario": "5"},
    ),
    Caso(
        "processos.conceder_credencial",
        (9, 110, 5),
        {},
        "POST",
        "/processo/9/credenciamento/conceder",
        {"unidade": "110", "usuario": "5"},
    ),
    Caso(
        "processos.renunciar_credencial",
        (9,),
        {},
        "POST",
        "/processo/9/credenciamento/renunciar",
        {},
    ),
    Caso(
        "processos.cassar_credencial",
        (9, 33),
        {},
        "POST",
        "/processo/9/credenciamento/cassar",
        {"atividade": "33"},
    ),
    Caso(
        "processos.listar_credenciais",
        (9,),
        {"pagina": 1},
        "GET",
        "/processo/9/credenciamento/listar",
        {"start": "1"},
    ),
    Caso(
        "processos.consultar_formatado",
        ("n",),
        {},
        "GET",
        "/processo/consultar",
        {"protocoloFormatado": "n"},
        obsoleto=True,
    ),
    Caso("processos.detalhar", (9,), {}, "GET", "/processo/consultar/9", {}, obsoleto=True),
    Caso(
        "processos.listar_unidades",
        (9,),
        {},
        "GET",
        "/processo/listar/unidades/9",
        {},
        obsoleto=True,
    ),
    Caso(
        "processos.listar_tipos",
        (),
        {"filtro": "t", "favoritos": False, "limite": 10, "inicio": 1},
        "GET",
        "/processo/tipo/listar",
        {"filter": "t", "favoritos": "N", "limit": "10", "start": "1"},
        obsoleto=True,
    ),
    Caso(
        "processos.template_tipo",
        (100,),
        {},
        "GET",
        "/processo/tipo/template",
        {"id": "100"},
        obsoleto=True,
    ),
    Caso(
        "processos.agendar_retorno_programado",
        (33, 110, date(2024, 3, 1)),
        {"usuario": 5},
        "POST",
        "/processo/agendar/retorno/programado",
        {"atividadeEnvio": "33", "unidade": "110", "dtProgramada": "01/03/2024", "usuario": "5"},
        obsoleto=True,
    ),
    # atividades
    Caso(
        "atividades.listar",
        (9,),
        {"limite": 5},
        "GET",
        "/atividade/listar",
        {"procedimento": "9", "limit": "5"},
    ),
    Caso(
        "atividades.lancar_andamento",
        (9, "d"),
        {},
        "POST",
        "/atividade/lancar/andamento/processo",
        {"protocolo": "9", "descricao": "d"},
    ),
    # assinantes
    Caso("assinantes.listar", (), {"filtro": "c"}, "GET", "/assinante/listar", {"filter": "c"}),
    Caso("assinantes.listar_orgaos", (), {"limite": 5}, "GET", "/assinante/orgao", {"limit": "5"}),
    # grupos de acompanhamento
    Caso(
        "grupos_acompanhamento.listar",
        (),
        {"filtro": "g"},
        "GET",
        "/grupoacompanhamento/listar",
        {"filter": "g"},
    ),
    Caso(
        "grupos_acompanhamento.cadastrar",
        ("g",),
        {},
        "POST",
        "/grupoacompanhamento/cadastrar",
        {"nome": "g"},
    ),
    Caso(
        "grupos_acompanhamento.alterar",
        (2, "g"),
        {},
        "POST",
        "/grupoacompanhamento/2/alterar",
        {"nome": "g"},
    ),
    Caso(
        "grupos_acompanhamento.excluir",
        ([2, 3],),
        {},
        "POST",
        "/grupoacompanhamento/excluir",
        {"grupos": "2,3"},
    ),
    Caso(
        "acompanhamentos_especiais.listar",
        (),
        {"grupo_acompanhamento": 2},
        "GET",
        "/acompanhamentoespecial/listar",
        {"grupoAcompanhamento": "2"},
    ),
    # modelos de documento
    Caso(
        "modelos_documento.listar_grupos",
        (),
        {"filtro": "m"},
        "GET",
        "/protocolomodelo/grupo/listar",
        {"filter": "m"},
    ),
    Caso(
        "modelos_documento.listar",
        (),
        {"grupo": 1, "tipo_filtro": "U"},
        "GET",
        "/protocolomodelo/listar",
        {"grupoProtocoloModelo": "1", "tipoFiltro": "U"},
    ),
    # contatos, hipoteses legais, series
    Caso(
        "contatos.pesquisar",
        (),
        {"filtro": "ana", "id_grupo_contato": 3},
        "GET",
        "/contato/pesquisar",
        {"filter": "ana", "idGrupoContato": "3"},
    ),
    Caso("contatos.criar", ("Ana",), {}, "POST", "/contato/criar", {"nome": "Ana"}),
    Caso(
        "hipoteses_legais.pesquisar",
        (1,),
        {"filtro": "h"},
        "GET",
        "/hipoteseLegal/pesquisar",
        {"nivelAcesso": "1", "filter": "h"},
    ),
    Caso(
        "series.pesquisar_externos",
        (),
        {"filtro": "of"},
        "GET",
        "/serie/externo/pesquisar",
        {"filter": "of"},
    ),
    # marcadores
    Caso("marcadores.pesquisar", (), {"ativo": True}, "GET", "/marcador/pesquisar", {"ativo": "S"}),
    Caso("marcadores.listar_cores", (), {}, "GET", "/marcador/cores/listar", {}),
    Caso("marcadores.criar", ("m", 3), {}, "POST", "/marcador/criar", {"nome": "m", "idCor": "3"}),
    Caso(
        "marcadores.alterar",
        (4, "m", 3),
        {},
        "POST",
        "/marcador/4/alterar",
        {"nome": "m", "idCor": "3"},
    ),
    Caso("marcadores.excluir", ([4],), {}, "POST", "/marcador/excluir", {"marcadores": "4"}),
    Caso(
        "marcadores.desativar", ([4, 5],), {}, "POST", "/marcador/desativar", {"marcadores": "4,5"}
    ),
    Caso("marcadores.reativar", ([4],), {}, "POST", "/marcador/reativar", {"marcadores": "4"}),
    Caso(
        "marcadores.marcar_processo",
        (9, 4, "t"),
        {},
        "POST",
        "/marcador/processo/9/marcar",
        {"marcador": "4", "texto": "t"},
    ),
    Caso("marcadores.consultar_processo", (9,), {}, "GET", "/marcador/processo/9/consultar", {}),
    Caso(
        "marcadores.listar_historico_processo",
        (9,),
        {"limite": 5, "pagina": 0},
        "GET",
        "/marcador/processo/9/historico/listar",
        {"limit": "5", "start": "0"},
    ),
]

PUBLICAS = {"orgaos.listar", "orgaos.listar_contextos"}


def _metodo(client: SEI, nome: str) -> Any:
    alvo: Any = client
    for parte in nome.split("."):
        alvo = getattr(alvo, parte)
    return alvo


@pytest.mark.parametrize("caso", CASOS, ids=[caso.nome for caso in CASOS])
@responses.activate
def test_rota(client: SEI, caso: Caso) -> None:
    responses.add(caso.http, API + caso.caminho, json={"sucesso": True, "data": []})
    metodo = _metodo(client, caso.nome)
    if caso.obsoleto:
        with pytest.warns(DeprecationWarning, match="obsoleta"):
            metodo(*caso.args, **caso.kwargs)
    else:
        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            metodo(*caso.args, **caso.kwargs)

    request = responses.calls[0].request
    assert request.method == caso.http
    url = urlsplit(request.url)
    assert url.path == urlsplit(API).path + caso.caminho
    if caso.http == "GET":
        enviado = parse_qs(url.query, keep_blank_values=True)
    else:
        assert not url.query
        corpo = request.body or ""
        enviado = parse_qs(corpo if isinstance(corpo, str) else corpo.decode())
    assert {chave: valores[0] for chave, valores in enviado.items()} == caso.campos
    assert all(len(valores) == 1 for valores in enviado.values())
    if caso.nome in PUBLICAS:
        assert "token" not in request.headers
    else:
        assert request.headers["token"] == TOKEN


def test_todas_as_rotas_do_servidor_estao_cobertas() -> None:
    """130 rotas no MdWsSeiServicosV2.php, menos ``/autenticar`` (test_client),
    ``/documento/incluir`` (stub não suportado), baixar anexo e criar documento externo
    (test_documentos)."""
    assert len({(caso.http, caso.caminho) for caso in CASOS}) == len(CASOS) == 126
