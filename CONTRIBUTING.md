# Contribuindo

## Ambiente

Com [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

## Verificações

```bash
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run pytest -m "not integration"
uv build && uvx twine check --strict dist/*
```

## Fluxo de trabalho

- Trabalhe num branch descritivo, nunca direto em `main`.
- Faça commits pequenos no padrão [Conventional Commits](https://www.conventionalcommits.org/):
  eles definem a próxima versão e o changelog (`fix:` → patch, `feat:` → minor;
  `feat!:`/`BREAKING CHANGE:` → minor enquanto a versão for 0.x).
- Toda rota nova entra na tabela de `tests/unit/test_rotas.py`, que verifica método,
  caminho e parâmetros enviados. O HTTP é simulado com `responses`.
  `test_todas_as_rotas_do_servidor_estao_cobertas` conta as rotas do
  `MdWsSeiServicosV2.php`: atualize o número quando o mod-wssei ganhar rotas.
- Docstrings em português, no estilo Google.

## Releases

O workflow `.github/workflows/ci.yml` roda lint, testes (Python 3.10–3.14) e build a cada
push e pull request. Em `main`, o [release-please](https://github.com/googleapis/release-please):

1. mantém aberto um PR `chore(main): release X.Y.Z` com a nova versão (em
   `src/wssei/__init__.py` e `.release-please-manifest.json`) e o `CHANGELOG.md`;
2. quando esse PR é mesclado, cria a tag `vX.Y.Z` e o GitHub Release;
3. no mesmo run, o job `publish` envia ao PyPI os pacotes gerados por esse commit.

Não altere a versão à mão.

### Configuração única

- **PyPI, Trusted Publishing**: em <https://pypi.org/manage/account/publishing/>, adicione
  um *pending publisher* com projeto `python-wssei`, owner `brunomartins03`, repositório
  `python-wssei`, workflow `ci.yml` e environment `pypi`. Nenhum token é necessário.
- **GitHub**: crie o environment `pypi` (Settings → Environments) e, em Settings →
  Actions → General, permita que o GitHub Actions crie pull requests.
- PRs abertos pelo release-please com o `GITHUB_TOKEN` não disparam o CI. Para que os
  checks rodem no PR de release, configure um token próprio em `token:` na action.

## Testes de integração

Os testes marcados `integration` só rodam com estas variáveis definidas, e apenas leem
dados:

| Variável | Significado |
|---|---|
| `SEI_URL` | Endereço de uma instância **de teste** do SEI com o mod-wssei |
| `SEI_USUARIO` / `SEI_SENHA` | Credenciais |
| `SEI_ORGAO` / `SEI_UNIDADE` | Opcionais |
| `SEI_VERIFY_TLS=0` | Desliga a verificação TLS (certificados autoassinados) |

```bash
uv run pytest -m integration
```

Nunca aponte para uma instância de produção.
