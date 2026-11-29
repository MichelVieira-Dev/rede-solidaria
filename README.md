# Rede Solidária

Sistema web de gestão para associações comunitárias que distribuem alimentos, roupas e
itens de higiene a famílias em situação de vulnerabilidade.

O projeto nasceu da Experiência Prática I da disciplina **Projeto de Software** (CST em
Análise e Desenvolvimento de Sistemas), a partir do problema identificado em uma
associação de bairro: os registros de famílias atendidas, doações recebidas e atuação de
voluntários eram feitos em cadernos e conversas de aplicativo de mensagem, o que gerava
perda de informação, retrabalho e dificuldade para priorizar quem mais precisa.

## O problema

- Informações espalhadas entre caderno, planilha e WhatsApp.
- Nenhuma visão de estoque: itens acabavam ou eram distribuídos em excesso.
- Priorização feita "de memória", sem critério objetivo.
- Prestação de contas para doadores lenta e imprecisa.

## A solução (MVP)

| Funcionalidade | O que resolve |
| --- | --- |
| Cadastro de famílias | Centraliza dados e calcula prioridade (0 a 5) por composição familiar e tempo sem atendimento |
| Registro de doações | Controla entrada de itens por categoria e doador |
| Registro de atendimentos | Baixa automática no estoque com bloqueio de retirada acima do saldo |
| Painel de indicadores | Mostra famílias prioritárias, estoque crítico, taxa de registros completos e atendimentos do mês |

**ODS relacionado:** ODS 2 – Fome zero e agricultura sustentável, com apoio ao ODS 1
(Erradicação da pobreza), ao melhorar a capacidade de atendimento e a priorização das
famílias mais vulneráveis.

## Arquitetura

```
app/
  main.py          rotas HTTP (FastAPI + Jinja2)
  repositorio.py   consultas e comandos no SQLite
  regras.py        regras de negócio (prioridade, estoque, indicadores)
  database.py      conexão e esquema do banco
  templates/       telas (Jinja2)
  static/          estilos
tests/             testes automatizados (pytest)
.github/workflows/ pipeline de integração contínua
```

Decisões técnicas:

- **Python + FastAPI**: linguagem autorizada na disciplina, com documentação automática
  em `/docs` e baixo custo de manutenção para a associação.
- **SQLite**: banco em arquivo, sem servidor, adequado ao volume da associação.
- **Regras isoladas em `regras.py`**: facilita testar sem banco e reaproveitar em outra
  interface no futuro.

## Como executar

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Acesse <http://127.0.0.1:8000>. A documentação da API fica em `/docs`.

## Testes

```bash
pytest -q
```

A suíte cobre cálculo de prioridade, controle de estoque, bloqueio de retirada acima do
saldo, indicadores e as páginas principais.

## Integração contínua

O workflow `.github/workflows/ci.yml` roda a cada push e pull request: instala as
dependências, executa os testes em Python 3.11 e 3.12 e sobe a aplicação para validar o
endpoint `/health`.

## Indicadores acompanhados

| Indicador | Tipo | Coleta |
| --- | --- | --- |
| Taxa de registros completos | Quantitativo | `GET /api/indicadores` |
| Famílias prioritárias na fila | Quantitativo | Painel `/dashboard` |
| Itens em estoque crítico (< 5 un.) | Quantitativo | Painel `/dashboard` |
| Atendimentos nos últimos 30 dias | Quantitativo | `GET /api/indicadores` |
