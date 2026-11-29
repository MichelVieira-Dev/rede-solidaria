# Critérios de aceite — Rede Solidária

Formato Gherkin, usado para validar o MVP com a coordenação da associação.

```gherkin
# language: pt

Funcionalidade: Cadastro de famílias atendidas
  Como coordenação da associação
  Quero cadastrar as famílias atendidas
  Para não depender de cadernos e mensagens soltas

  Cenário: Cadastro de família com dados completos
    Dado que estou na tela de famílias
    Quando informo o responsável "Maria de Souza", bairro "Jardim Aurora",
      telefone "11 98877-1122", 6 pessoas e 3 crianças
    Então a família aparece na lista com prioridade 5
    E o registro conta como completo no indicador de qualidade

  Cenário: Cadastro sem bairro e telefone
    Dado que cadastro uma família apenas com o nome do responsável
    Então a família é salva
    E o indicador "taxa de registros completos" diminui

  Cenário: Cadastro inválido
    Quando tento cadastrar uma família sem nome
    Então o sistema recusa o cadastro
    E exibe mensagem de erro

Funcionalidade: Controle de doações e estoque
  Cenário: Entrada de doação
    Quando registro 20 cestas básicas doadas pelo "Mercado Bom Preço"
    Então o saldo do item passa a ser 20

  Cenário: Consumo do estoque pelo atendimento
    Dado que existem 20 cestas básicas em estoque
    Quando registro um atendimento de 2 cestas para a família "Maria de Souza"
    Então o saldo do item passa a ser 18
    E o atendimento aparece na lista com o nome do voluntário

  Cenário: Bloqueio de retirada acima do saldo
    Dado que o saldo do item é 3
    Quando tento registrar um atendimento de 5 unidades
    Então o sistema recusa a operação com a mensagem "Estoque insuficiente"
    E o saldo permanece 3

  Cenário: Alerta de estoque crítico
    Dado que um item tem saldo menor que 5
    Então ele aparece destacado no painel de indicadores

Funcionalidade: Prioridade de atendimento
  Cenário: Família grande com crianças e sem atendimento recente
    Dado uma família com 6 pessoas, 3 crianças e sem atendimento há mais de 30 dias
    Então a prioridade calculada é 5
    E ela aparece no topo da fila de atendimento

  Cenário: Família atendida recentemente
    Dado uma família de 2 pessoas atendida hoje
    Então a prioridade calculada é 0

Funcionalidade: Painel de indicadores
  Cenário: Leitura dos indicadores
    Quando acesso o painel de indicadores
    Então vejo o total de famílias, famílias prioritárias,
      taxa de registros completos, itens em estoque crítico
      e atendimentos dos últimos 30 dias
```
