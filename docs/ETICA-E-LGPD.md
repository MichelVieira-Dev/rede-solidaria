# Ética, privacidade e LGPD

O sistema trata dados pessoais de famílias em situação de vulnerabilidade, o que exige
cuidado maior do que o de um cadastro comum.

## Dados coletados (minimização)

| Dado | Finalidade | Obrigatório? |
| --- | --- | --- |
| Nome do responsável | Identificar a família no atendimento | Sim |
| Bairro | Organizar a distribuição e evitar deslocamento desnecessário | Não |
| Telefone | Avisar sobre a entrega | Não |
| Número de pessoas e crianças | Calcular prioridade de atendimento | Sim |
| Histórico de atendimentos | Evitar duplicidade e medir cobertura | Automático |

Não são coletados: CPF, RG, endereço completo, renda, dados de saúde, foto ou qualquer
documento. Isso reduz o risco em caso de vazamento e atende ao princípio da minimização
(art. 6º, III, da LGPD).

## Base legal e consentimento

- Base legal: execução de projeto social com consentimento do responsável no momento do
  cadastro (art. 7º, I e art. 11, I).
- O cadastro é feito presencialmente pela coordenação, que explica a finalidade e o
  direito de exclusão a qualquer momento.
- Crianças e adolescentes: apenas a quantidade é registrada, nunca nome ou dado individual.

## Acessos

- Uso restrito à coordenação e aos voluntários que fazem atendimento.
- Recomendação de uma conta por pessoa (sem login compartilhado).
- Dados de demonstração usados em prints e relatórios são fictícios.

## Riscos e mitigações

| Risco | Impacto | Mitigação |
| --- | --- | --- |
| Exposição da lista de famílias | Alto (estigma) | Acesso restrito, sem exportação pública |
| Uso do telefone para outras finalidades | Médio | Uso apenas para avisar sobre entrega |
| Perda do banco SQLite | Médio | Backup diário fora do servidor |
| Registro de dado sensível por engano | Alto | Campos fixos, sem texto livre de saúde |

## Dilemas enfrentados no projeto

1. **Priorizar famílias x não criar ranking de "quem é mais pobre".** A prioridade é
   interna, usada para ordenar a fila de entrega, e não é divulgada às famílias.
2. **Registrar histórico x expor vulnerabilidade.** O histórico fica restrito à
   coordenação; o relatório para doadores usa apenas números agregados.
3. **Tecnologia x realidade do parceiro.** Optei por sistema web simples, que roda em
   qualquer celular, em vez de app nativo — menos recurso, mais aderência.
