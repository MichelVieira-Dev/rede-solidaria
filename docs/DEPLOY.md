# Publicação e monitoramento

## Versão publicada

- Release: `v1.0.0` (tag no Git)
- Imagem: construída a partir do `Dockerfile` na raiz do repositório
- Endpoints de verificação: `/health` (status da aplicação) e `/api/indicadores`
  (indicadores de resultado em JSON)

## Como publicar

### Opção 1 — Docker (qualquer servidor)

```bash
docker build -t rede-solidaria:1.0.0 .
docker run -d --name rede-solidaria -p 8000:8000 -v "$PWD/data:/srv/data" rede-solidaria:1.0.0
```

O container tem `HEALTHCHECK` a cada 30 s consultando `/health`. Se a aplicação parar de
responder, o orquestrador (Docker Compose, Swarm, Kubernetes, Render, Railway) reinicia o
serviço automaticamente.

### Opção 2 — execução direta

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Opção 3 — plataforma com deploy a partir do GitHub

O repositório já contém `Dockerfile`, então plataformas como Render, Railway ou Fly.io
conseguem publicar apenas conectando o repositório e apontando a porta 8000.

## Monitoramento

| O que monitorar | Como | Frequência | Ação esperada |
| --- | --- | --- | --- |
| Disponibilidade | `GET /health` | 30 s (healthcheck do container) | Reinício automático se falhar 3 vezes |
| Erros de aplicação | Log do `uvicorn` (stderr) | Contínuo | Investigar stack trace e abrir issue |
| Indicadores de uso | `GET /api/indicadores` | Semanal | Comparar com a meta do ODS |
| Crescimento do banco | Tamanho do arquivo `.db` | Mensal | Backup antes de qualquer migração |
| Backup | Cópia do arquivo `.db` | Diário | Guardar 7 cópias rotativas |

## Rotina de backup

```bash
sqlite3 rede_solidaria.db ".backup 'backup-$(date +%F).db'"
```

O backup deve ficar fora do container (volume montado), conforme o exemplo da Opção 1.
