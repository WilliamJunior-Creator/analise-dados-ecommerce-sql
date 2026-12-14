# Insights para o negócio

> Resumo escrito para gestores (sem jargão técnico). Todos os números abaixo saem dos arquivos em
> [`resultados/`](resultados/), gerados pelas consultas SQL deste repositório sobre a base pública da Olist
> (≈ 100 mil pedidos de e-commerce no Brasil, set/2016 a out/2018).

**Visão geral da base:** 98.199 pedidos válidos (sem cancelados/indisponíveis), faturamento de
**R$ 15,74 milhões** (produtos + frete), **ticket médio de R$ 160,29**, prazo médio de entrega de
**12,6 dias**, **6,8%** dos pedidos entregues com atraso e nota média de avaliação **4,12** (de 1 a 5).
Fonte: `resultados/00_kpis_gerais.csv`.

---

## 1. A loja mais que dobrou de tamanho, mas o crescimento parou em 2018

- O faturamento saiu de **R$ 136,9 mil** em jan/2017 para a faixa de **R$ 1,0 a 1,16 milhão por mês** em 2018.
- De jan a ago/2018 a loja faturou **R$ 8,60 milhões**, **140,4% a mais** que no mesmo período de 2017 (R$ 3,58 milhões).
- O maior mês foi **novembro/2017 (Black Friday): R$ 1,17 milhão, +53,4%** em relação a outubro. Em dezembro o faturamento caiu 26,5%.
- Porém, de mar/2018 a ago/2018 o faturamento ficou estável/caindo (de R$ 1,15 mi para R$ 997 mil).

**O que fazer:** preparar estoque, atendimento e transportadoras com antecedência para novembro;
investigar por que o crescimento estagnou no 1º semestre de 2018 (marketing, sortimento, concorrência?).

📄 `resultados/01_faturamento_mensal.csv` · 📊 `resultados/graficos/01_faturamento_mensal.png`

## 2. Poucas categorias sustentam a receita

- As **10 maiores categorias somam 62,4%** da receita de produtos; as 3 primeiras sozinhas somam **25,9%**:
  beleza & saúde (R$ 1,26 mi; 9,3%), relógios & presentes (R$ 1,20 mi; 8,9%) e cama, mesa & banho (R$ 1,04 mi; 7,7%).
- **Relógios & presentes** é a 2ª em receita com bem menos pedidos que cama, mesa & banho
  (5.604 contra 9.399), porque o preço médio por item é mais que o dobro (R$ 200,70 contra R$ 93,36).

**O que fazer:** proteger a disponibilidade de estoque dessas 10 categorias (ruptura nelas custa caro) e
usar categorias de ticket alto, como relógios, em campanhas focadas em receita.

📄 `resultados/02_top10_categorias.csv` · 📊 `resultados/graficos/02_top10_categorias.png`

## 3. Atraso na entrega é o que mais derruba a satisfação do cliente

| Situação da entrega | Pedidos | Nota média | % de notas 1 ou 2 |
|---|---:|---:|---:|
| No prazo ou antes | 89.443 | **4,29** | 9,2% |
| Atraso de 1 a 3 dias | 1.852 | 3,29 | 32,2% |
| Atraso de 4 a 7 dias | 1.748 | 2,11 | 67,6% |
| Atraso de 8 a 14 dias | 1.446 | 1,67 | 80,1% |
| Atraso de 15+ dias | 1.335 | 1,73 | 78,2% |

- Só **1 a 3 dias de atraso já tiram 1 ponto inteiro** da nota (4,29 → 3,29).
- Pedidos atrasados são apenas **6,7%** dos pedidos entregues e avaliados, mas respondem por **32,5% de todas as notas ruins** (1 ou 2).

**O que fazer:** tratar prazo de entrega como indicador de satisfação. Avisar o cliente antes do atraso
acontecer e priorizar a correção dos atrasos tende a melhorar a reputação da loja mais do que qualquer outra ação isolada.
(Observação: é uma relação observada nos dados, não um experimento controlado.)

📄 `resultados/05_avaliacao_x_atraso.csv` · 📊 `resultados/graficos/04_nota_x_atraso.png`

## 4. Onde estão os atrasos: Nordeste em % e Rio de Janeiro em volume

- Média nacional: **6,8%** dos pedidos entregues após a data prometida.
- **Todos os 9 estados do Nordeste ficam acima da média**. Alagoas é o pior caso: **21,4%** dos pedidos
  atrasam (mais de 3× a média), seguido de Maranhão (17,4%) e Sergipe (15,2%).
- **Rio de Janeiro** tem 12,1% de atraso, mas como é um mercado grande, concentra **22,9% de todos os atrasos
  do país** (1.495 pedidos), tendo só 12,8% das entregas. É o estado onde uma melhoria traz o maior ganho absoluto.
- Para comparação, São Paulo tem 42,0% das entregas e só 4,5% de atraso.

**O que fazer:** revisar transportadoras e prazos prometidos para o Nordeste; abrir uma frente específica
para a operação do Rio de Janeiro.

📄 `resultados/04_atrasos_estado.csv` · 📊 `resultados/graficos/03_atrasos_por_estado.png`

## 5. Norte: entrega lenta e frete caro, mas pouco atraso (porque o prazo prometido é longo)

- Os clientes do Norte esperam mais: **Roraima 29,4 dias, Amapá 27,2 e Amazonas 26,4** em média,
  contra **8,8 dias em São Paulo**.
- Mesmo assim, AM, AP e RO estão entre os estados com **menos atraso** (2,8% a 3,0%), porque o prazo
  prometido nesses estados é de 39 a 46 dias, o que dá **19 dias de folga** em média entre a entrega e a data prometida.
- O frete pesa mais longe do Sudeste: no Norte o **frete médio é R$ 41,39 (18,5% do valor do pedido)**,
  contra **R$ 19,90 (13,2%)** no Sudeste. O ticket médio do Norte também é o maior (R$ 223,41).

**O que fazer:** testar prazos prometidos mais realistas (mais curtos) no Norte. Prazo longo demais
pode afastar o cliente antes da compra (hipótese a validar com dados de conversão, que esta base não tem).
Avaliar frete subsidiado ou parcerias logísticas regionais.

📄 `resultados/03_prazo_entrega_estado.csv` · `resultados/06_ticket_frete_regiao.csv`

---

### Limitações (para ler os números com o devido cuidado)

- Dados reais, porém **anonimizados e antigos (2016–2018)**, de um marketplace (Olist). Servem para
  demonstrar o método, não para descrever o e-commerce brasileiro de hoje.
- "Atraso" foi definido comparando o **dia** da entrega com o **dia** prometido (a data prometida não tem horário).
  Outras análises da mesma base que comparam data e hora encontram percentuais um pouco maiores.
- Estados pequenos (RR, AP, AC) têm menos de 100 pedidos entregues, então os percentuais deles oscilam mais.
- Relação entre atraso e nota é **correlação**: outros fatores (produto, vendedor) também influenciam a avaliação.
