# Análise de Dados de E-commerce com SQL, Python e Excel

> Análise de **~100 mil pedidos reais** de um e-commerce brasileiro (Olist, 2016–2018) para responder
> perguntas de negócio sobre **faturamento, categorias, prazo de entrega, atrasos, satisfação do cliente e frete**.
> Pipeline completo: download dos dados → banco SQLite → 6 consultas SQL → CSV, Excel e gráficos → insights para gestão.

![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas%20%7C%20matplotlib-3776AB?logo=python&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-openpyxl-217346?logo=microsoftexcel&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-em%20constru%C3%A7%C3%A3o-F2C811?logo=powerbi&logoColor=black)

---

## 🎯 Problema

Uma loja online precisa saber, com dados e não com "achismo":

1. O faturamento está crescendo? Qual a sazonalidade?
2. Quais categorias sustentam a receita?
3. Quanto tempo o cliente espera pela entrega em cada estado?
4. Onde a loja mais atrasa entregas?
5. O atraso afeta a avaliação do cliente? Quanto?
6. Quanto cada região gasta por pedido e quanto paga de frete?

São perguntas do dia a dia de áreas de **e-commerce, backoffice, operações/logística e BI**.

## 💡 Solução

| Etapa | O que foi feito | Arquivo |
|---|---|---|
| 1. Coleta | Download automático dos CSVs públicos da Olist, com validação das colunas | [`scripts/baixar_dados.py`](scripts/baixar_dados.py) |
| 2. Banco de dados | Carga em SQLite (6 tabelas + tabela auxiliar de UF/região do IBGE) e índices | [`scripts/carregar_sqlite.py`](scripts/carregar_sqlite.py) |
| 3. Análise em SQL | 6 consultas comentadas em português, uma por pergunta de negócio | [`sql/`](sql/) |
| 4. Relatórios | CSVs, planilha Excel formatada (1 aba por consulta) e 4 gráficos | [`scripts/rodar_analises.py`](scripts/rodar_analises.py) |
| 5. Comunicação | 5 insights escritos para um gestor não técnico | [`INSIGHTS.md`](INSIGHTS.md) |
| 6. Dashboard | Guia para o dashboard de 1 página no Power BI (em construção) | [`powerbi/`](powerbi/) |

**Recursos de SQL usados:** `JOIN` (até 4 tabelas), `LEFT JOIN`, `GROUP BY`, `HAVING`, `CTE` (`WITH`),
`CASE WHEN`, funções de janela (`LAG`, `RANK`, `ROW_NUMBER`, `SUM() OVER`), funções de data (`julianday`, `strftime`).

## 🛠️ Stack

- **SQL** (SQLite): toda a lógica de negócio está nas consultas
- **Python 3**: `pandas` (ler/gravar dados), `matplotlib` (gráficos), `openpyxl` (Excel formatado)
- **Excel**: `resultados/analise.xlsx`, pronto para quem não usa Python
- **Power BI**: dashboard a partir dos CSVs ([guia](powerbi/README.md))

## ▶️ Como rodar

Pré-requisito: Python 3.10+ instalado. Testado com Python 3.14, pandas 3.1, matplotlib 3.11 e openpyxl 3.1.

**Windows (PowerShell):**

```powershell
git clone https://github.com/WilliamJunior-Creator/analise-dados-ecommerce-sql.git
cd analise-dados-ecommerce-sql
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts/baixar_dados.py      # baixa ~55 MB para dados/brutos/ (não precisa de login)
python scripts/carregar_sqlite.py   # cria dados/ecommerce.db
python scripts/rodar_analises.py    # gera tudo em resultados/
```

**Linux / macOS:** igual, trocando a ativação por `source .venv/bin/activate`.

**Teste rápido sem baixar nada** (amostra de 2.000 pedidos já incluída no repositório; os números
ficam diferentes dos oficiais):

```bash
python scripts/carregar_sqlite.py --origem dados/amostra --banco dados/amostra.db
python scripts/rodar_analises.py --banco dados/amostra.db --saida resultados_amostra
```

Também dá para abrir `dados/ecommerce.db` no [DB Browser for SQLite](https://sqlitebrowser.org/) e rodar
os arquivos de `sql/` manualmente.

## 📊 Principais resultados

> Números calculados pelo código sobre a base completa (98.199 pedidos válidos, set/2016 a out/2018).
> Detalhes e recomendações em **[INSIGHTS.md](INSIGHTS.md)**.

| Indicador | Valor |
|---|---:|
| Faturamento total (produtos + frete) | **R$ 15,74 milhões** |
| Ticket médio por pedido | **R$ 160,29** |
| Prazo médio de entrega | **12,6 dias** |
| Pedidos entregues com atraso | **6,8%** |
| Nota média de avaliação (1 a 5) | **4,12** |

- **Crescimento:** jan–ago/2018 faturou **R$ 8,60 mi, +140,4%** sobre jan–ago/2017. Pico em **nov/2017 (Black Friday): R$ 1,17 mi, +53,4%** sobre outubro.
- **Concentração:** as **10 maiores categorias somam 62,4%** da receita; beleza & saúde lidera com R$ 1,26 mi (9,3%).
- **Atraso derruba a nota:** pedidos no prazo têm nota média **4,29**; com 4 a 7 dias de atraso, **2,11**. Os pedidos atrasados são **6,7%** dos entregues avaliados, mas geram **32,5% das notas ruins** (1 ou 2).
- **Onde atrasa:** **todos os 9 estados do Nordeste** estão acima da média nacional (Alagoas: **21,4%**). O **Rio de Janeiro** concentra **22,9% de todos os atrasos** do país.
- **Frete e distância:** no Norte o frete médio é **R$ 41,39 (18,5% do pedido)**, contra **R$ 19,90 (13,2%)** no Sudeste; Roraima espera **29,4 dias** pela entrega, São Paulo **8,8**.

### Gráficos

![Faturamento mensal](resultados/graficos/01_faturamento_mensal.png)

![Top 10 categorias](resultados/graficos/02_top10_categorias.png)

![% de pedidos atrasados por estado](resultados/graficos/03_atrasos_por_estado.png)

![Nota média x atraso](resultados/graficos/04_nota_x_atraso.png)

### Dashboard Power BI

🚧 **Em construção.** O dashboard de 1 página (KPIs + filtros por estado, região, categoria e período)
está sendo montado a partir de [`resultados/powerbi_base_agregada.csv`](resultados/powerbi_base_agregada.csv),
seguindo o [guia em powerbi/README.md](powerbi/README.md).

## 🗂️ Estrutura do repositório

```
analise-dados-ecommerce-sql/
├── README.md
├── INSIGHTS.md                  # insights de negócio para gestores
├── LICENSE                      # MIT (código) — dados: CC BY-NC-SA 4.0
├── requirements.txt
├── dados/
│   ├── amostra/                 # 2.000 pedidos (1,2 MB) para teste rápido
│   ├── brutos/                  # CSVs completos (baixados, fora do Git)
│   └── ecommerce.db             # banco SQLite (gerado, fora do Git)
├── scripts/
│   ├── baixar_dados.py          # download + validação dos CSVs
│   ├── carregar_sqlite.py       # CSV -> SQLite
│   ├── rodar_analises.py        # SQL -> CSV, Excel e gráficos
│   └── gerar_amostra.py         # gera dados/amostra/
├── sql/
│   ├── 01_faturamento_mensal.sql
│   ├── 02_top10_categorias_receita.sql
│   ├── 03_prazo_entrega_estado.sql
│   ├── 04_pedidos_atrasados_estado.sql
│   ├── 05_avaliacao_x_atraso.sql
│   ├── 06_ticket_frete_regiao.sql
│   └── extra_base_powerbi.sql   # base agregada para o Power BI
├── resultados/
│   ├── 00_kpis_gerais.csv ... 06_ticket_frete_regiao.csv
│   ├── powerbi_base_agregada.csv
│   ├── analise.xlsx             # 1 aba por consulta
│   └── graficos/                # 4 gráficos PNG
└── powerbi/
    └── README.md                # guia passo a passo do dashboard
```

### Modelo de dados (SQLite)

| Tabela | Linhas | Liga com |
|---|---:|---|
| `pedidos` (status e datas de compra, entrega e prazo prometido) | 99.441 | `clientes` por `customer_id` |
| `itens_pedido` (preço e frete de cada item) | 112.650 | `pedidos` por `order_id`; `produtos` por `product_id` |
| `clientes` (cidade e UF) | 99.441 | `estados_regioes` por `customer_state = uf` |
| `produtos` (categoria) | 32.951 | `traducao_categorias` por `product_category_name` |
| `avaliacoes` (nota de 1 a 5) | 99.224 | `pedidos` por `order_id` |
| `traducao_categorias` (pt → en) | 71 | |
| `estados_regioes` (UF → estado → região IBGE, criada no projeto) | 27 | |

As tabelas têm nomes em português; as colunas mantêm os nomes originais da Olist, para facilitar a comparação com outras análises da mesma base.

**Regras de negócio adotadas** (detalhadas no cabeçalho de cada `.sql`): pedidos cancelados/indisponíveis
não entram no faturamento; atraso = dia da entrega posterior ao dia prometido; faturamento = produtos + frete;
o gráfico mensal usa jan/2017 a ago/2018 (meses com dados completos).

## 🤖 Desenvolvido com apoio de IA (Claude Code / OpenClaw)

Este projeto foi feito com apoio de inteligência artificial: usei o **Claude Code** (Anthropic), por meio do
assistente **OpenClaw**, para estruturar o repositório e gerar a primeira versão dos scripts Python, das
consultas SQL e dos textos.

- **Nenhum número foi "inventado" pela IA:** todos os resultados do README e do `INSIGHTS.md` saem da
  execução do código sobre os dados públicos e podem ser reproduzidos com os 3 comandos acima.
- As regras de negócio (o que conta como atraso, quais pedidos entram no faturamento, qual período usar)
  estão documentadas nos arquivos `.sql` para que qualquer pessoa possa conferir e discordar.
- O dashboard do Power BI está sendo montado por mim, manualmente, seguindo o guia da pasta `powerbi/`.

Considero saber usar IA com responsabilidade (entendendo, revisando e validando o que ela produz) parte do
trabalho atual de quem trabalha com dados.

## 📚 Fonte dos dados e licença

- **Dataset:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce),
  baixado do repositório público oficial da Olist: [github.com/olist/work-at-olist-data](https://github.com/olist/work-at-olist-data).
  Dados reais e anonimizados de pedidos feitos na Olist Store entre 2016 e 2018.
- **Licença dos dados:** [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (uso não comercial,
  com atribuição). A amostra em `dados/amostra/` e os arquivos de `resultados/` são derivados dessa base e seguem a mesma licença.
- **Licença do código:** [MIT](LICENSE).

## 👤 Autor

**William Aparecido de Oliveira Junior** · Itupeva/SP

- GitHub: [github.com/WilliamJunior-Creator](https://github.com/WilliamJunior-Creator)
- LinkedIn: [linkedin.com/in/willaparec](https://www.linkedin.com/in/willaparec)

Buscando oportunidades como **Analista de Dados Júnior, Assistente de Backoffice ou Operações de E-commerce**.
