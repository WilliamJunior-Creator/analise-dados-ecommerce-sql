"""
Roda todas as consultas da pasta sql/ no banco SQLite e gera:

    resultados/<consulta>.csv        um CSV por consulta (separador ';' e vírgula decimal,
                                     abre direto no Excel em português)
    resultados/analise.xlsx          uma aba por consulta, cabeçalho formatado
    resultados/graficos/*.png        4 gráficos em matplotlib
    resultados/powerbi_base_agregada.csv  base para o dashboard do Power BI

Uso:
    python scripts/rodar_analises.py
    python scripts/rodar_analises.py --banco outro.db --saida outra_pasta
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # gera imagens sem precisar de janela
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]

# arquivo .sql -> (nome do resultado / aba do Excel, descrição curta)
CONSULTAS = {
    "01_faturamento_mensal.sql": ("01_faturamento_mensal", "Faturamento mensal (jan/2017 a ago/2018)"),
    "02_top10_categorias_receita.sql": ("02_top10_categorias", "Top 10 categorias por receita"),
    "03_prazo_entrega_estado.sql": ("03_prazo_entrega_estado", "Prazo médio de entrega por estado"),
    "04_pedidos_atrasados_estado.sql": ("04_atrasos_estado", "% de pedidos atrasados por estado"),
    "05_avaliacao_x_atraso.sql": ("05_avaliacao_x_atraso", "Nota média de avaliação x atraso"),
    "06_ticket_frete_regiao.sql": ("06_ticket_frete_regiao", "Ticket médio e frete médio por região"),
}
CONSULTA_POWERBI = "extra_base_powerbi.sql"

COR_PRINCIPAL = "#1F4E79"
COR_DESTAQUE = "#C0392B"
COR_NEUTRA = "#8FAADC"


# ----------------------------------------------------------------------------- formatação pt-BR
def numero_br(valor: float, casas: int = 0) -> str:
    """1234567.8 -> '1.234.567,8'"""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def reais_br(valor: float, casas: int = 2) -> str:
    return f"R$ {numero_br(valor, casas)}"


def reais_compacto(valor: float) -> str:
    if abs(valor) >= 1_000_000:
        return f"R$ {numero_br(valor / 1_000_000, 2)} mi"
    if abs(valor) >= 1_000:
        return f"R$ {numero_br(valor / 1_000, 0)} mil"
    if valor == 0:
        return "R$ 0"
    return reais_br(valor)


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def mes_br(aaaa_mm: str) -> str:
    ano, mes = aaaa_mm.split("-")
    return f"{MESES[int(mes) - 1]}/{ano[2:]}"


# ----------------------------------------------------------------------------- execução
def rodar_sql(con: sqlite3.Connection, arquivo: Path) -> pd.DataFrame:
    return pd.read_sql_query(arquivo.read_text(encoding="utf-8"), con)


def salvar_csv(df: pd.DataFrame, caminho: Path) -> None:
    # ';' + vírgula decimal = abre certinho no Excel/Power BI configurados em pt-BR
    df.to_csv(caminho, index=False, sep=";", decimal=",", encoding="utf-8-sig")


def salvar_excel(resultados: dict[str, tuple[str, pd.DataFrame]], caminho: Path) -> None:
    cabecalho_fonte = Font(bold=True, color="FFFFFF")
    cabecalho_fundo = PatternFill("solid", fgColor=COR_PRINCIPAL.lstrip("#"))

    with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
        # aba de capa explicando o conteúdo
        capa = pd.DataFrame(
            [(nome, descricao) for nome, (descricao, _) in resultados.items()],
            columns=["aba", "o que mostra"],
        )
        capa.loc[len(capa)] = ["", ""]
        capa.loc[len(capa)] = ["fonte", "Brazilian E-Commerce Public Dataset by Olist (CC BY-NC-SA 4.0)"]
        capa.loc[len(capa)] = ["gerado por", "scripts/rodar_analises.py"]
        capa.to_excel(writer, sheet_name="LEIA-ME", index=False)

        for nome, (_, df) in resultados.items():
            df.to_excel(writer, sheet_name=nome[:31], index=False)

        for ws in writer.book.worksheets:
            ws.freeze_panes = "A2"
            for celula in ws[1]:
                celula.font = cabecalho_fonte
                celula.fill = cabecalho_fundo
                celula.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            ws.row_dimensions[1].height = 32
            for idx, coluna in enumerate(ws.columns, start=1):
                maior = max(len(str(c.value)) if c.value is not None else 0 for c in coluna)
                ws.column_dimensions[get_column_letter(idx)].width = min(max(12, maior + 2), 60)
                for c in coluna[1:]:
                    if isinstance(c.value, float):
                        c.number_format = "#,##0.00"
                    elif isinstance(c.value, int):
                        c.number_format = "#,##0"
            ws.auto_filter.ref = ws.dimensions


# ----------------------------------------------------------------------------- gráficos
def estilo_eixos(ax) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)


def grafico_faturamento(df: pd.DataFrame, destino: Path) -> None:
    fig, ax = plt.subplots(figsize=(11, 5))
    rotulos = [mes_br(m) for m in df["mes"]]
    ax.bar(rotulos, df["faturamento"], color=COR_PRINCIPAL)
    pico = df["faturamento"].idxmax()
    ax.bar(rotulos[pico], df.loc[pico, "faturamento"], color=COR_DESTAQUE)
    ax.annotate(
        f"Pico: {reais_compacto(df.loc[pico, 'faturamento'])}\n({rotulos[pico]} - Black Friday)",
        xy=(pico, df.loc[pico, "faturamento"]),
        xytext=(pico - 6, df.loc[pico, "faturamento"] * 1.02),
        arrowprops={"arrowstyle": "->", "color": COR_DESTAQUE},
        color=COR_DESTAQUE, fontsize=10,
    )
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: reais_compacto(v)))
    ax.set_title("Faturamento mensal (produtos + frete) - jan/2017 a ago/2018", fontsize=13, loc="left")
    ax.set_ylabel("Faturamento")
    ax.set_ylim(0, df["faturamento"].max() * 1.18)
    plt.xticks(rotation=45, ha="right")
    estilo_eixos(ax)
    fig.tight_layout()
    fig.savefig(destino, dpi=130)
    plt.close(fig)


def grafico_categorias(df: pd.DataFrame, destino: Path) -> None:
    dados = df.sort_values("receita")
    fig, ax = plt.subplots(figsize=(10, 5.5))
    barras = ax.barh(dados["categoria"], dados["receita"], color=COR_PRINCIPAL)
    for barra, receita, part in zip(barras, dados["receita"], dados["participacao_pct"]):
        ax.text(
            barra.get_width() * 1.01, barra.get_y() + barra.get_height() / 2,
            f"{reais_compacto(receita)} ({numero_br(part, 1)}%)", va="center", fontsize=9,
        )
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: reais_compacto(v)))
    ax.set_xlim(0, dados["receita"].max() * 1.3)
    ax.set_title("Top 10 categorias por receita de produtos (set/2016 a out/2018)", fontsize=13, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(destino, dpi=130)
    plt.close(fig)


def grafico_atrasos(df: pd.DataFrame, destino: Path) -> None:
    dados = df.sort_values("atrasados_pct", ascending=False)
    media = float(dados["atrasados_pct_brasil"].iloc[0])
    cores = [COR_DESTAQUE if v > media else COR_NEUTRA for v in dados["atrasados_pct"]]
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(dados["uf"], dados["atrasados_pct"], color=cores)
    ax.axhline(media, color="black", linestyle="--", linewidth=1)
    ax.text(len(dados) - 0.5, media + 0.4, f"Média Brasil: {numero_br(media, 1)}%", ha="right", fontsize=10)
    ax.yaxis.set_major_locator(MultipleLocator(2))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{numero_br(v, 0)}%"))
    ax.set_title(
        "% de pedidos entregues após a data prometida, por estado do cliente\n"
        "(vermelho = acima da média nacional)", fontsize=13, loc="left",
    )
    ax.set_ylabel("Pedidos atrasados (%)")
    ax.set_xlabel("Estado (UF)")
    estilo_eixos(ax)
    fig.tight_layout()
    fig.savefig(destino, dpi=130)
    plt.close(fig)


def grafico_nota_atraso(df: pd.DataFrame, destino: Path) -> None:
    rotulos = [f[3:] for f in df["faixa_atraso"]]  # tira o prefixo "1. "
    cores = [COR_PRINCIPAL] + [COR_DESTAQUE] * (len(df) - 1)
    fig, ax = plt.subplots(figsize=(10, 5))
    barras = ax.bar(rotulos, df["nota_media"], color=cores)
    for barra, nota, ruins, qtd in zip(barras, df["nota_media"], df["notas_ruins_1_2_pct"], df["pedidos"]):
        ax.text(
            barra.get_x() + barra.get_width() / 2, barra.get_height() + 0.05,
            f"{numero_br(nota, 2)}\n{numero_br(ruins, 0)}% notas 1-2\n({numero_br(qtd)} pedidos)",
            ha="center", va="bottom", fontsize=9,
        )
    ax.set_ylim(0, 5.9)
    ax.set_ylabel("Nota média (1 a 5)")
    ax.set_title(
        "Nota média de avaliação por faixa de atraso na entrega\n"
        "(pedidos entregues com avaliação; atraso = dias após a data prometida)",
        fontsize=13, loc="left",
    )
    estilo_eixos(ax)
    fig.tight_layout()
    fig.savefig(destino, dpi=130)
    plt.close(fig)


# ----------------------------------------------------------------------------- KPIs gerais
def calcular_kpis(base_pbi: pd.DataFrame, fat: pd.DataFrame) -> pd.DataFrame:
    """KPIs da base toda, calculados a partir da base agregada (cada pedido conta 1 vez)."""
    pedidos = int(base_pbi["pedidos"].sum())
    faturamento = float(base_pbi["faturamento"].sum())
    entregues = int(base_pbi["pedidos_entregues"].sum())
    atrasados = int(base_pbi["pedidos_atrasados"].sum())
    avaliados = int(base_pbi["pedidos_avaliados"].sum())
    jan_ago_17 = float(fat[fat["mes"].between("2017-01", "2017-08")]["faturamento"].sum())
    jan_ago_18 = float(fat[fat["mes"].between("2018-01", "2018-08")]["faturamento"].sum())
    linhas = [
        ("pedidos_validos", pedidos, "pedidos com itens, exceto cancelados/indisponíveis (set/2016-out/2018)"),
        ("faturamento_total", round(faturamento, 2), "produtos + frete, R$"),
        ("receita_produtos", round(float(base_pbi["receita_produtos"].sum()), 2), "R$"),
        ("receita_frete", round(float(base_pbi["receita_frete"].sum()), 2), "R$"),
        ("ticket_medio", round(faturamento / pedidos, 2), "R$ por pedido (produtos + frete)"),
        ("pedidos_entregues", entregues, "status delivered com data de entrega"),
        ("pedidos_atrasados", atrasados, "entregues após a data prometida"),
        ("atrasados_pct", round(100 * atrasados / entregues, 1), "% dos entregues"),
        ("prazo_medio_entrega_dias", round(float(base_pbi["soma_dias_entrega"].sum()) / entregues, 1),
         "compra -> entrega, dias"),
        ("pedidos_avaliados", avaliados, "pedidos com ao menos 1 avaliação"),
        ("nota_media", round(float(base_pbi["soma_notas"].sum()) / avaliados, 2), "1 a 5"),
        ("faturamento_jan_ago_2017", round(jan_ago_17, 2), "R$"),
        ("faturamento_jan_ago_2018", round(jan_ago_18, 2), "R$"),
        ("crescimento_jan_ago_2018_vs_2017_pct", round(100 * (jan_ago_18 / jan_ago_17 - 1), 1), "%"),
    ]
    return pd.DataFrame(linhas, columns=["indicador", "valor", "observacao"])


# ----------------------------------------------------------------------------- resumo no terminal
def imprimir_resumo(r: dict[str, tuple[str, pd.DataFrame]]) -> None:
    fat = r["01_faturamento_mensal"][1]
    cat = r["02_top10_categorias"][1]
    prazo = r["03_prazo_entrega_estado"][1]
    atr = r["04_atrasos_estado"][1]
    nota = r["05_avaliacao_x_atraso"][1]
    reg = r["06_ticket_frete_regiao"][1]

    print("\n================ RESUMO (números reais calculados agora) ================")
    print(r["00_kpis_gerais"][1].to_string(index=False))

    jan17 = fat.iloc[0]
    pico = fat.loc[fat["faturamento"].idxmax()]
    ultimo = fat.iloc[-1]
    print(f"\nFaturamento {jan17['mes']}: {reais_br(jan17['faturamento'])} | pico {pico['mes']}: "
          f"{reais_br(pico['faturamento'])} ({numero_br(pico['variacao_mes_anterior_pct'], 1)}% vs mês anterior)"
          f" | {ultimo['mes']}: {reais_br(ultimo['faturamento'])}")

    print("\nTop 3 categorias:")
    for _, linha in cat.head(3).iterrows():
        print(f"  {linha['posicao']}. {linha['categoria']}: {reais_br(linha['receita'])} ({linha['participacao_pct']}%)")
    print(f"  Top 10 somam {cat['participacao_acumulada_pct'].iloc[-1]}% da receita")

    print("\nPrazo médio - mais lentos:", prazo.head(3)[["uf", "prazo_medio_dias"]].values.tolist(),
          "| mais rápidos:", prazo.tail(3)[["uf", "prazo_medio_dias"]].values.tolist())
    print("Atraso - piores:", atr.head(3)[["uf", "atrasados_pct"]].values.tolist(),
          "| melhores:", atr.tail(3)[["uf", "atrasados_pct"]].values.tolist(),
          "| Brasil:", atr["atrasados_pct_brasil"].iloc[0])
    print("\nNota x atraso:")
    print(nota.to_string(index=False))
    print("\nRegiões:")
    print(reg.to_string(index=False))


def main() -> int:
    parser = argparse.ArgumentParser(description="Roda as análises SQL e gera CSV, Excel e gráficos.")
    parser.add_argument("--banco", type=Path, default=RAIZ / "dados" / "ecommerce.db")
    parser.add_argument("--saida", type=Path, default=RAIZ / "resultados")
    args = parser.parse_args()

    if not args.banco.exists():
        print(f"[erro] banco não encontrado: {args.banco}\nRode antes: python scripts/carregar_sqlite.py",
              file=sys.stderr)
        return 1

    pasta_graficos = args.saida / "graficos"
    pasta_graficos.mkdir(parents=True, exist_ok=True)
    pasta_sql = RAIZ / "sql"

    resultados: dict[str, tuple[str, pd.DataFrame]] = {}
    with sqlite3.connect(args.banco) as con:
        for arquivo, (nome, descricao) in CONSULTAS.items():
            df = rodar_sql(con, pasta_sql / arquivo)
            salvar_csv(df, args.saida / f"{nome}.csv")
            resultados[nome] = (descricao, df)
            print(f"[ok] {arquivo:<36} -> {nome}.csv ({len(df)} linhas)")
        base_pbi = rodar_sql(con, pasta_sql / CONSULTA_POWERBI)
        salvar_csv(base_pbi, args.saida / "powerbi_base_agregada.csv")
        print(f"[ok] {CONSULTA_POWERBI:<36} -> powerbi_base_agregada.csv ({len(base_pbi)} linhas)")

    kpis = calcular_kpis(base_pbi, resultados["01_faturamento_mensal"][1])
    salvar_csv(kpis, args.saida / "00_kpis_gerais.csv")
    resultados = {"00_kpis_gerais": ("KPIs gerais da base completa", kpis), **resultados}
    print("[ok] 00_kpis_gerais.csv")

    salvar_excel(resultados, args.saida / "analise.xlsx")
    print("[ok] analise.xlsx")

    grafico_faturamento(resultados["01_faturamento_mensal"][1], pasta_graficos / "01_faturamento_mensal.png")
    grafico_categorias(resultados["02_top10_categorias"][1], pasta_graficos / "02_top10_categorias.png")
    grafico_atrasos(resultados["04_atrasos_estado"][1], pasta_graficos / "03_atrasos_por_estado.png")
    grafico_nota_atraso(resultados["05_avaliacao_x_atraso"][1], pasta_graficos / "04_nota_x_atraso.png")
    print("[ok] 4 gráficos em", pasta_graficos)

    imprimir_resumo(resultados)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
