# python-wssei

Cliente Python **não oficial** da API REST do SEI (Sistema Eletrônico de Informações),
exposta pelo módulo [mod-wssei](https://github.com/pengovbr/mod-wssei) (`/api/v2`).

> Projeto independente, sem vínculo com o MGI, o PEN ou os mantenedores do SEI e do
> mod-wssei. Status: alfa. As rotas e os parâmetros vêm do código-fonte e do swagger do
> mod-wssei 3.0.x e ainda não foram validados contra um servidor real.

## Instalação

```bash
pip install python-wssei
# ou
uv add python-wssei
```

Requer Python 3.10+. O pacote é importado como `wssei`.

## Uso rápido

```python
from wssei import SEI, paginar

with SEI("https://sei.orgao.gov.br", usuario="ana.silva", senha="...", orgao=0) as sei:
    sei.unidade = 110000001                       # unidade em que as operações são feitas

    for processo in paginar(sei.processos.listar, tipo="R"):
        print(processo)

    criado = sei.processos.criar(
        tipo_processo=100000349,
        nivel_acesso=0,
        especificacao="Aquisição de material",
        assuntos=[79],
        interessados=[100000010],
    )

    sei.documentos.criar_externo(
        criado.dados["IdProcedimento"],
        id_serie=8,
        data_elaboracao="23/07/2025",
        nivel_acesso=0,
        anexo="oficio.pdf",
    )

    sei.processos.enviar(
        criado.dados["ProtocoloFormatado"], [110000002], manter_aberto_unidade=True
    )
```

A URL pode ser o endereço do SEI (`https://host` ou `https://host/sei`) ou a URL completa
da API (`.../modulos/wssei/controlador_ws.php/api/v2`).

## Autenticação

Com `usuario` e `senha`, o cliente chama `POST /autenticar` no primeiro uso e envia o
token no cabeçalho `token` das requisições seguintes. O token do mod-wssei **expira à
meia-noite do servidor**; quando o servidor responde 403, o cliente se autentica de novo e
repete a requisição uma vez.

```python
sessao = sei.autenticar()      # Sessao: token, id_usuario, sigla, nome, unidades...
SEI(url, token=sessao.token)   # reutiliza um token sem guardar a senha
```

A unidade não fica no token: o cliente envia `sei.unidade` no cabeçalho `unidade` de
toda requisição.

As rotas `orgaos.listar()` e `orgaos.listar_contextos()` são públicas e não autenticam.

## Respostas

O mod-wssei devolve tudo num envelope `{sucesso, mensagem, data, total}`. O cliente
desembrulha:

| Tipo de método | Devolve |
|---|---|
| listagens (`listar*`, `pesquisar*`) | `Pagina`: iterável, com `itens` e `total` |
| consultas (`consultar*`, `visualizar*`) | o `data` da resposta (normalmente um `dict`) |
| ações (`criar`, `enviar`, `assinar`...) | `Resposta`: `mensagem` e `dados` |

`Pagina.bruto` e `Resposta.bruto` guardam o envelope original.

O servidor converte **todos os valores em texto** (ids e números chegam como `"123"`) e
aplica `htmlspecialchars` a eles. O cliente desfaz as entidades HTML (`&amp;` → `&`); para
receber o texto como o servidor envia, use `SEI(..., desescapar_html=False)`.

## Paginação

As listagens aceitam `limite` (registros por página) e `pagina` (número da página,
**a partir de 0**). `paginar()` percorre todas as páginas:

```python
sei.processos.listar(limite=50, pagina=2)
for documento in paginar(sei.documentos.listar, 123456, tamanho=100):
    ...
```

## Parâmetros

Os parâmetros são nomes em português, em `snake_case`; o cliente os converte para os
nomes do servidor (`nivel_acesso` → `nivelAcesso`, `filtro` → `filter`). Os valores são
codificados assim:

| Python | Enviado |
|---|---|
| `True` / `False` | `S` / `N` (sinalizadores do SEI) |
| `date`, `datetime` | `dd/mm/aaaa` |
| lista ou tupla | `1,2,3` |
| `None` | parâmetro omitido |

O servidor converte o texto recebido para ISO-8859-1: caracteres fora desse conjunto
(emoji, por exemplo) chegam como `?`.

## Erros

| Exceção | Quando |
|---|---|
| `OperacaoError` | o servidor respondeu `{"sucesso": false}`, quase sempre com HTTP 200 (`mensagem`, `mensagens`, `excecao`) |
| `AutenticacaoError` | usuário ou senha inválidos, ou credenciais ausentes |
| `TokenInvalidoError` | HTTP 403: token inválido ou expirado |
| `NaoAutorizadoError` | HTTP 401: token ausente, ou módulo inativo/incompatível com a versão do SEI |
| `ServidorError` | HTTP 5xx |
| `SEIHTTPError` | outros status não 2xx (base das três anteriores) |

Todas herdam de `SEIError`.

## Documentos

```python
sei.documentos.criar_interno(proc, id_serie=12, nivel_acesso=0, id_texto_padrao_interno=3)
sei.documentos.criar_externo(proc, id_serie=8, data_elaboracao=date.today(),
                             nivel_acesso=0, anexo=b"...", nome_anexo="oficio.pdf")

anexo = sei.documentos.baixar_anexo(documento)
anexo.html        # documentos do editor do SEI
anexo.conteudo    # documentos externos (bytes), com anexo.nome e anexo.tipo_conteudo

sei.documentos.assinar(documento, orgao=0, cargo="Analista", login="ana.silva",
                       senha="...", usuario=100000001)
```

## Recursos

| Atributo | Rotas | Cobre |
|---|---|---|
| `sei.autenticar()`, `versao()`, `parametros_upload()` | `/autenticar`, `/versao`, `/upload` | sessão e informações do servidor |
| `sei.orgaos` | `/orgao`, `/contexto` | órgãos e contextos (públicas) |
| `sei.usuarios` | `/usuario` | listar, pesquisar, unidades do usuário, trocar unidade |
| `sei.unidades` | `/unidade` | pesquisar unidades, outras unidades, textos padrão |
| `sei.processos` | `/processo` | consultar, listar, pesquisar, criar, alterar, enviar, receber, concluir, reabrir, sobrestar, ciência, atribuição, acompanhamento especial, credenciais, assuntos, interessados, relacionados |
| `sei.documentos` | `/documento` | listar, consultar, visualizar, baixar, criar e alterar (interno e externo), assinar, ciência, assinaturas, tipos de conferência |
| `sei.blocos_assinatura` | `/bloco/assinatura` | CRUD, disponibilizar, retornar, documentos, assinar, anotações |
| `sei.blocos_internos` | `/bloco/interno` | CRUD, processos, anotações |
| `sei.atividades` | `/atividade` | andamentos do processo, lançar andamento |
| `sei.anotacoes`, `sei.observacoes` | `/anotacao`, `/observacao` | cadastrar |
| `sei.marcadores` | `/marcador` | CRUD, cores, marcar processo, histórico |
| `sei.grupos_acompanhamento` | `/grupoacompanhamento` | CRUD |
| `sei.acompanhamentos_especiais` | `/acompanhamentoespecial` | listar |
| `sei.modelos_documento` | `/protocolomodelo` | modelos e grupos de modelos |
| `sei.contatos` | `/contato` | pesquisar, criar |
| `sei.hipoteses_legais` | `/hipoteseLegal` | pesquisar |
| `sei.series` | `/serie` | tipos de documento externo |
| `sei.assinantes` | `/assinante` | cargos de assinatura, órgãos |

Para uma rota sem método próprio, use `sei.request(método, caminho, params=..., data=...)`,
que devolve o envelope já verificado.

### Rotas obsoletas

Rotas marcadas `@Deprecated` no swagger do mod-wssei funcionam, mas emitem
`DeprecationWarning`: `documentos.assinar_varios`, `link_edicao`, `template_tipo`,
`pesquisar_tipos`, `listar_secoes`, `alterar_secoes`; `processos.consultar_formatado`,
`detalhar`, `listar_unidades`, `listar_tipos`, `template_tipo`,
`agendar_retorno_programado`; `blocos_*.anotar`.

`POST /documento/incluir` não é suportada: no servidor ela é um stub de teste com dados
fixos.

### Comportamentos conhecidos do servidor

- `orgaos.listar_contextos(orgao)` e `processos.verificar_acesso(protocolo)`: no mod-wssei
  3.0.6 o parâmetro do caminho não chega à regra de negócio (variável indefinida no PHP),
  então o resultado não depende dele.
- Uma senha errada faz o servidor esperar 3 segundos antes de responder.

## Contribuição

Veja [CONTRIBUTING.md](CONTRIBUTING.md).

## Licença

[MIT](LICENSE).
