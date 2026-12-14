"""
Gera uma AMOSTRA pequena (< 2 MB) dos dados da Olist em dados/amostra/.

Serve para quem quer testar o projeto em segundos, sem baixar ~60 MB.
Sorteia N pedidos (semente fixa = sempre a mesma amostra) e mantém só as linhas
relacionadas a eles nas outras tabelas, preservando as chaves (JOINs continuam funcionando).

ATENÇÃO: os números calculados com a amostra NÃO são os do README.
Os resultados oficiais do projeto vêm da base completa.

Uso:
    python scripts/gerar_amostra.py                       # lê de dados/brutos/
    python scripts/gerar_amostra.py --pedidos 2000 --origem PASTA
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
SEMENTE = 42


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera amostra pequena dos dados da Olist.")
    parser.add_argument("--origem", type=Path, default=RAIZ / "dados" / "brutos")
    parser.add_argument("--destino", type=Path, default=RAIZ / "dados" / "amostra")
    parser.add_argument("--pedidos", type=int, default=2000)
    args = parser.parse_args()

    ler = lambda nome: pd.read_csv(args.origem / nome, dtype={"customer_zip_code_prefix": str},  # noqa: E731
                                   encoding="utf-8-sig")
    pedidos = ler("olist_orders_dataset.csv").sample(n=args.pedidos, random_state=SEMENTE)
    itens = ler("olist_order_items_dataset.csv")
    itens = itens[itens["order_id"].isin(pedidos["order_id"])]
    clientes = ler("olist_customers_dataset.csv")
    clientes = clientes[clientes["customer_id"].isin(pedidos["customer_id"])]
    produtos = ler("olist_products_dataset.csv")
    produtos = produtos[produtos["product_id"].isin(itens["product_id"])]
    avaliacoes = ler("olist_order_reviews_dataset.csv")
    avaliacoes = avaliacoes[avaliacoes["order_id"].isin(pedidos["order_id"])]
    traducao = ler("product_category_name_translation.csv")

    args.destino.mkdir(parents=True, exist_ok=True)
    saidas = {
        "olist_orders_dataset.csv": pedidos.sort_values("order_purchase_timestamp"),
        "olist_order_items_dataset.csv": itens,
        "olist_customers_dataset.csv": clientes,
        "olist_products_dataset.csv": produtos,
        "olist_order_reviews_dataset.csv": avaliacoes,
        "product_category_name_translation.csv": traducao,
    }
    total = 0
    for nome, df in saidas.items():
        caminho = args.destino / nome
        df.to_csv(caminho, index=False, encoding="utf-8")
        total += caminho.stat().st_size
        print(f"[ok] {nome:<40} {len(df):>6} linhas")
    print(f"\nAmostra salva em {args.destino} ({total / 1024 / 1024:.2f} MB no total)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
