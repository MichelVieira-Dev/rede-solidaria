# Evidências — Experiência Prática III

Repositório: <https://github.com/MichelVieira-Dev/rede-solidaria>

## 1. Configuração do repositório

- Repositório público criado no GitHub com branch principal `main`.
- Estrutura do projeto:

```
app/            aplicação FastAPI (rotas, regras, repositório, templates, estáticos)
tests/          suíte de testes automatizados (pytest)
.github/        pipeline de integração contínua
docs/evidencias prints de funcionamento
pytest.ini      configuração de importação dos testes
requirements.txt
README.md
```

## 2. Histórico de commits

| Hash | Mensagem |
| --- | --- |
| `f078b88` | chore: estrutura inicial do projeto e schema do banco |
| `189ee84` | feat: regras de negócio de prioridade e controle de estoque |
| `018baef` | feat: persistência de famílias, doações e atendimentos |
| `4f63365` | feat: interface web para cadastro de famílias e doações |
| `f96d510` | feat: painel de indicadores de resultado |
| `22dc7d4` | test: testes automatizados das regras de negócio e das telas |
| `12372be` | ci: pipeline de integração contínua com testes e health check |
| `8526551` | fix: configura pythonpath do pytest e executa via python -m no CI |
| `ddd7075` | feat: página de registro de atendimentos com baixa de estoque |

## 3. Pull requests revisados

- **PR #1** — `ci/github-actions` → `main`: pipeline de integração contínua.
  - Primeira execução falhou (`ModuleNotFoundError: No module named 'app'`).
  - Correção aplicada no próprio PR (`pytest.ini` + `python -m pytest`).
  - Segunda execução: **All checks have passed** → merge realizado.
- **PR #2** — `feature/registro-atendimentos` → `main`: tela de atendimentos com baixa de estoque.
  - CI verde em Python 3.11 e 3.12 → merge realizado.

Histórico: <https://github.com/MichelVieira-Dev/rede-solidaria/pulls?q=is%3Apr>

## 4. Execução dos testes automatizados

```text
$ python -m pytest -q
34 passed, 1 warning in 2.01s
```

Cobertura funcional:

- Cálculo de prioridade das famílias (composição familiar e tempo sem atendimento).
- Registro de doações e cálculo de saldo em estoque.
- Bloqueio de retirada acima do estoque e de atendimento para família/doação inexistente.
- Atualização do último atendimento da família.
- Indicadores (famílias prioritárias, registros completos, estoque crítico, atendimentos).
- Páginas principais e endpoint `/api/indicadores`.

## 5. Pipeline de integração contínua

Arquivo: `.github/workflows/ci.yml`

Etapas: checkout → setup Python (matriz 3.11 e 3.12) → instalação de dependências →
`python -m pytest -q` → subida da aplicação com `uvicorn` → `curl /health`.

Status: <https://github.com/MichelVieira-Dev/rede-solidaria/actions>

## 6. Evidências de funcionamento

Capturadas com a aplicação rodando localmente (`uvicorn app.main:app --port 8000`) e
dados de demonstração (4 famílias, 4 doações, 3 atendimentos).

| Arquivo | Tela | O que demonstra |
| --- | --- | --- |
| `01-inicio.png` | Painel inicial | Indicadores do dia, famílias prioritárias e últimas doações |
| `02-familias.png` | Famílias | Cadastro e fila com prioridade calculada |
| `03-doacoes.png` | Doações | Estoque com saldo após distribuição e alerta de estoque crítico |
| `04-atendimentos.png` | Atendimentos | Registro de entrega com baixa automática no estoque |
| `05-indicadores.png` | Indicadores | Taxa de registros completos, fila de prioridade e resumo por categoria |

## 7. Indicadores medidos na demonstração

```json
{
  "familias_cadastradas": 4,
  "familias_prioritarias": 2,
  "taxa_registros_completos": 0.75,
  "itens_em_estoque_critico": 1,
  "atendimentos_ultimos_30_dias": 3
}
```

Endpoint: `GET /api/indicadores`
