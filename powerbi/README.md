# Dashboard no Power BI: guia passo a passo

Guia para montar **1 página** de dashboard no **Power BI Desktop (Windows)** usando os CSVs de `resultados/`.
Tempo estimado: 1h30 a 2h na primeira vez.

> Status: **pendente** (o arquivo `.pbix` e o print serão adicionados nesta pasta).

---

## 0. Antes de começar

1. Instale o **Power BI Desktop** (gratuito) pela Microsoft Store ou em <https://powerbi.microsoft.com/desktop>.
2. Garanta que os arquivos existem (já vêm no repositório ou são gerados por `python scripts/rodar_analises.py`):
   - `resultados/powerbi_base_agregada.csv` → **base principal do dashboard** (mês × estado × categoria)
   - `resultados/00_kpis_gerais.csv` → números de conferência
   - `resultados/02_top10_categorias.csv`, `resultados/06_ticket_frete_regiao.csv` (opcionais)
3. Os CSVs usam **`;` como separador e vírgula como decimal** (padrão brasileiro).

### Dicionário da base `powerbi_base_agregada.csv`

| Coluna | O que é |
|---|---|
| `mes` | mês da compra (`AAAA-MM`) |
| `uf`, `nome_estado`, `regiao` | estado e região do **cliente** |
| `categoria` | categoria principal do pedido (categoria do item mais caro) |
| `pedidos` | quantidade de pedidos |
| `receita_produtos`, `receita_frete`, `faturamento` | valores em R$ (faturamento = produtos + frete) |
| `pedidos_entregues`, `pedidos_atrasados` | entregues / entregues depois da data prometida |
| `soma_dias_entrega` | soma dos dias compra→entrega (para calcular a média certa) |
| `pedidos_avaliados`, `soma_notas` | para calcular a nota média certa |

> Por que "soma" em vez de "média"? Média de médias dá resultado errado quando os grupos têm tamanhos
> diferentes. Somando e dividindo no Power BI, a média fica correta para qualquer filtro.

---

## 1. Importar os dados

1. **Página Inicial → Obter dados → Texto/CSV** → escolha `resultados/powerbi_base_agregada.csv`.
2. Na janela de prévia confira: **Origem do arquivo = 65001: Unicode (UTF-8)** e **Delimitador = Ponto e vírgula**.
3. Clique em **Transformar dados** (abre o Power Query).
4. Confira os tipos das colunas:
   - Texto: `mes`, `uf`, `nome_estado`, `regiao`, `categoria`
   - Número inteiro: `pedidos`, `pedidos_entregues`, `pedidos_atrasados`, `pedidos_avaliados`
   - Número decimal: `receita_produtos`, `receita_frete`, `faturamento`, `soma_dias_entrega`, `soma_notas`
   - Se os decimais vierem errados (ex.: 13649 em vez de 136,49), selecione a coluna →
     botão direito → **Alterar tipo → Usando localidade… → Número decimal / Português (Brasil)**.
5. Crie a coluna de data: **Adicionar coluna → Coluna personalizada**
   - Nome: `Data`
   - Fórmula: `Date.FromText([mes] & "-01")`
   - Depois mude o tipo para **Data**.
6. Crie uma coluna `pais` com valor fixo `Brasil` (Adicionar coluna → Coluna personalizada → `"Brasil"`): ajuda o mapa a não confundir estados.
7. Renomeie a consulta para **`Vendas`** e clique em **Fechar e aplicar**.

## 2. Criar as medidas (DAX)

Na tabela `Vendas`: **Página Inicial → Nova medida**, uma de cada vez:

```DAX
Faturamento = SUM ( Vendas[faturamento] )

Pedidos = SUM ( Vendas[pedidos] )

Ticket Médio = DIVIDE ( [Faturamento], [Pedidos] )

Frete % do Faturamento = DIVIDE ( SUM ( Vendas[receita_frete] ), [Faturamento] )

% Pedidos Atrasados = DIVIDE ( SUM ( Vendas[pedidos_atrasados] ), SUM ( Vendas[pedidos_entregues] ) )

Prazo Médio (dias) = DIVIDE ( SUM ( Vendas[soma_dias_entrega] ), SUM ( Vendas[pedidos_entregues] ) )

Nota Média = DIVIDE ( SUM ( Vendas[soma_notas] ), SUM ( Vendas[pedidos_avaliados] ) )
```

Formatação (selecione a medida → aba **Ferramentas de medida**):
- `Faturamento` e `Ticket Médio`: Moeda, R$, 2 casas
- `% Pedidos Atrasados` e `Frete % do Faturamento`: Porcentagem, 1 casa
- `Prazo Médio (dias)`: decimal, 1 casa · `Nota Média`: decimal, 2 casas

### ✅ Conferência (sem nenhum filtro aplicado)

Os cartões devem bater com `resultados/00_kpis_gerais.csv`:

| Medida | Valor esperado |
|---|---|
| Faturamento | R$ 15.740.216,93 |
| Pedidos | 98.199 |
| Ticket Médio | R$ 160,29 |
| % Pedidos Atrasados | 6,8% |
| Prazo Médio (dias) | 12,6 |
| Nota Média | 4,12 |

Se algum valor não bater, revise os tipos de coluna do passo 1.4 (é quase sempre o separador decimal).

## 3. Montar a página (layout sugerido, 16:9)

```
┌──────────────────────────────────────────────────────────────────────┐
│ Título: Análise de Vendas e Logística | E-commerce (Olist 2016-2018) │
├────────┬────────┬────────┬────────┬────────┬─────────────────────────┤
│Fatura- │Pedidos │Ticket  │% Atra- │ Nota   │ Filtros (segmentações): │
│mento   │        │Médio   │sados   │ Média  │ • Período (Data)        │
├────────┴────────┴────────┴────────┴────────┤ • Região                │
│ Faturamento por mês (colunas)              │ • Estado (uf)           │
│                                            │ • Categoria             │
├─────────────────────┬──────────────────────┴─────────────────────────┤
│ Top 10 categorias   │ % Atrasados por estado    │ Tabela por região  │
│ (barras horizontais)│ (mapa ou barras)          │ ticket/frete/prazo │
└─────────────────────┴───────────────────────────┴────────────────────┘
```

### Visuais, um por um

1. **Título**: Inserir → Caixa de texto.
2. **5 cartões** (visual *Cartão*): `Faturamento`, `Pedidos`, `Ticket Médio`, `% Pedidos Atrasados`, `Nota Média`.
3. **Faturamento por mês**: *Gráfico de colunas clusterizado*
   - Eixo X: `Data` (use a hierarquia só com **Ano** e **Mês**, ou só `mes`)
   - Eixo Y: `Faturamento`
   - Dica: no painel de filtros desta visual, filtre `Data` entre **01/01/2017 e 31/08/2018**
     (meses com dados completos, igual ao gráfico do README).
4. **Top 10 categorias**: *Gráfico de barras clusterizado*
   - Eixo Y: `categoria` · Eixo X: `Faturamento`
   - Painel de filtros → `categoria` → Tipo de filtro **N superior** → **10** → por `Faturamento`.
5. **% atrasados por estado**: duas opções
   - *Mapa coroplético (Filled map)*: Local = `nome_estado` (em Modelo de dados → coluna → Categoria de dados = **Estado ou Província**),
     Saturação de cor = `% Pedidos Atrasados`. Se os mapas estiverem desativados:
     Arquivo → Opções → Segurança → marcar "Usar visuais de mapa e mapa coroplético".
   - *Gráfico de colunas* (mais simples): Eixo X = `uf`, Eixo Y = `% Pedidos Atrasados`, ordenado do maior para o menor.
     Adicione uma **linha constante** em 0,068 (Análise → Linha constante) com o rótulo "Média Brasil".
6. **Tabela por região**: visual *Tabela* com `regiao`, `Pedidos`, `Ticket Médio`, `Frete % do Faturamento`,
   `Prazo Médio (dias)`, `% Pedidos Atrasados`.
7. **Segmentações (filtros)**: 4 visuais *Segmentação de dados*
   - `Data` (estilo **Entre**, para escolher período)
   - `regiao` (estilo lista ou suspenso)
   - `uf` (suspenso, com "Selecionar tudo" ativado)
   - `categoria` (suspenso, com caixa de pesquisa)

### Acabamento

- Tema: Exibir → Temas → escolha um tema sóbrio (ex.: *Executivo*), ou use azul `#1F4E79` e vermelho `#C0392B`
  (mesmas cores dos gráficos do repositório).
- Formatação condicional na coluna `% Pedidos Atrasados` da tabela (fundo vermelho para valores altos).
- Rodapé em caixa de texto: "Fonte: Brazilian E-Commerce Public Dataset by Olist (CC BY-NC-SA 4.0)".
- Teste os filtros: selecione "Nordeste" e veja o `% Pedidos Atrasados` subir; selecione "SP" e veja cair.

## 4. Salvar e publicar no repositório

1. Salve como `powerbi/dashboard_ecommerce.pbix`.
2. Tire um print da página inteira (Win + Shift + S) e salve como `powerbi/dashboard.png`.
3. No `README.md` principal, troque o aviso "Dashboard Power BI: em construção" pela imagem:
   `![Dashboard Power BI](powerbi/dashboard.png)`.
4. Apague a linha "Status: pendente" deste arquivo.

## Observação importante sobre categorias

Nesta base, cada pedido entra **inteiro** na categoria do seu item mais caro (para não contar o mesmo
pedido duas vezes). Por isso, o faturamento por categoria no Power BI fica **um pouco diferente** de
`resultados/02_top10_categorias.csv`, que soma item por item e considera só o valor dos produtos.
Os dois estão corretos; só respondem perguntas um pouco diferentes. Vale citar isso numa entrevista,
pois mostra cuidado com a granularidade dos dados.
