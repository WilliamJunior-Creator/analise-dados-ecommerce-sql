"""
Baixa os CSVs do "Brazilian E-Commerce Public Dataset by Olist".

Fonte: repositório público oficial da Olist no GitHub
https://github.com/olist/work-at-olist-data (pasta /datasets)
Mesmos arquivos publicados no Kaggle: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
Licença dos dados: CC BY-NC-SA 4.0 (uso não comercial, com atribuição).

Uso:
    python scripts/baixar_dados.py                 # salva em dados/brutos/
    python scripts/baixar_dados.py --destino PASTA

Só usa a biblioteca padrão do Python (urllib), não precisa de login nem de chave de API.
"""

from __future__ import annotations

import argparse
import csv
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
URL_BASE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"

# arquivo -> colunas que precisam existir (checagem simples de que é o arquivo certo)
ARQUIVOS = {
    "olist_orders_dataset.csv": [
        "order_id", "customer_id", "order_status", "order_purchase_timestamp",
        "order_delivered_customer_date", "order_estimated_delivery_date",
    ],
    "olist_order_items_dataset.csv": ["order_id", "order_item_id", "product_id", "price", "freight_value"],
    "olist_customers_dataset.csv": ["customer_id", "customer_unique_id", "customer_city", "customer_state"],
    "olist_products_dataset.csv": ["product_id", "product_category_name"],
    "olist_order_reviews_dataset.csv": ["review_id", "order_id", "review_score"],
    "product_category_name_translation.csv": ["product_category_name", "product_category_name_english"],
}


def validar_cabecalho(caminho: Path, colunas: list[str]) -> None:
    with caminho.open(encoding="utf-8-sig", newline="") as f:
        cabecalho = next(csv.reader(f))
    faltando = [c for c in colunas if c not in cabecalho]
    if faltando:
        raise ValueError(f"{caminho.name}: colunas esperadas não encontradas: {faltando}")


def baixar(destino: Path, forcar: bool = False) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    for nome, colunas in ARQUIVOS.items():
        alvo = destino / nome
        if alvo.exists() and not forcar:
            print(f"[ok] {nome} já existe, pulando (use --forcar para baixar de novo)")
        else:
            url = URL_BASE + nome
            print(f"[..] baixando {url}")
            temporario = alvo.with_suffix(".parcial")
            with urllib.request.urlopen(url, timeout=120) as resp, temporario.open("wb") as out:
                while bloco := resp.read(1024 * 1024):
                    out.write(bloco)
            temporario.replace(alvo)
        validar_cabecalho(alvo, colunas)
        tamanho_mb = alvo.stat().st_size / 1024 / 1024
        print(f"[ok] {nome} ({tamanho_mb:.1f} MB) - cabeçalho validado")


def main() -> int:
    parser = argparse.ArgumentParser(description="Baixa o dataset público da Olist.")
    parser.add_argument("--destino", type=Path, default=RAIZ / "dados" / "brutos")
    parser.add_argument("--forcar", action="store_true", help="baixa de novo mesmo se o arquivo existir")
    args = parser.parse_args()
    try:
        baixar(args.destino, args.forcar)
    except Exception as erro:  # noqa: BLE001 - mensagem amigável para quem roda pela 1a vez
        print(f"[erro] {erro}", file=sys.stderr)
        return 1
    print(f"\nPronto! Arquivos em: {args.destino}")
    print("Próximo passo: python scripts/carregar_sqlite.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
