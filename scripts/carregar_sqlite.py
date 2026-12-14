"""
Carrega os CSVs da Olist em um banco SQLite (dados/ecommerce.db).

Tabelas criadas (nomes em português; colunas mantêm o nome original da Olist):
    pedidos              <- olist_orders_dataset.csv
    itens_pedido         <- olist_order_items_dataset.csv
    clientes             <- olist_customers_dataset.csv
    produtos             <- olist_products_dataset.csv
    avaliacoes           <- olist_order_reviews_dataset.csv
    traducao_categorias  <- product_category_name_translation.csv
    estados_regioes      <- tabela auxiliar criada aqui (UF -> estado -> região do IBGE)

Uso:
    python scripts/carregar_sqlite.py                          # lê de dados/brutos/
    python scripts/carregar_sqlite.py --origem dados/amostra   # roda com a amostra pequena
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]

TABELAS = {
    "pedidos": "olist_orders_dataset.csv",
    "itens_pedido": "olist_order_items_dataset.csv",
    "clientes": "olist_customers_dataset.csv",
    "produtos": "olist_products_dataset.csv",
    "avaliacoes": "olist_order_reviews_dataset.csv",
    "traducao_categorias": "product_category_name_translation.csv",
}

# CEPs/zip começam com zero: ler como texto para não perder o zero à esquerda
TIPOS_TEXTO = {
    "customer_zip_code_prefix": str,
}

ESTADOS = [
    ("AC", "Acre", "Norte"), ("AM", "Amazonas", "Norte"), ("AP", "Amapá", "Norte"),
    ("PA", "Pará", "Norte"), ("RO", "Rondônia", "Norte"), ("RR", "Roraima", "Norte"),
    ("TO", "Tocantins", "Norte"),
    ("AL", "Alagoas", "Nordeste"), ("BA", "Bahia", "Nordeste"), ("CE", "Ceará", "Nordeste"),
    ("MA", "Maranhão", "Nordeste"), ("PB", "Paraíba", "Nordeste"), ("PE", "Pernambuco", "Nordeste"),
    ("PI", "Piauí", "Nordeste"), ("RN", "Rio Grande do Norte", "Nordeste"), ("SE", "Sergipe", "Nordeste"),
    ("DF", "Distrito Federal", "Centro-Oeste"), ("GO", "Goiás", "Centro-Oeste"),
    ("MS", "Mato Grosso do Sul", "Centro-Oeste"), ("MT", "Mato Grosso", "Centro-Oeste"),
    ("ES", "Espírito Santo", "Sudeste"), ("MG", "Minas Gerais", "Sudeste"),
    ("RJ", "Rio de Janeiro", "Sudeste"), ("SP", "São Paulo", "Sudeste"),
    ("PR", "Paraná", "Sul"), ("RS", "Rio Grande do Sul", "Sul"), ("SC", "Santa Catarina", "Sul"),
]

INDICES = [
    "CREATE INDEX IF NOT EXISTS ix_pedidos_order ON pedidos(order_id)",
    "CREATE INDEX IF NOT EXISTS ix_pedidos_customer ON pedidos(customer_id)",
    "CREATE INDEX IF NOT EXISTS ix_itens_order ON itens_pedido(order_id)",
    "CREATE INDEX IF NOT EXISTS ix_itens_product ON itens_pedido(product_id)",
    "CREATE INDEX IF NOT EXISTS ix_clientes_customer ON clientes(customer_id)",
    "CREATE INDEX IF NOT EXISTS ix_produtos_product ON produtos(product_id)",
    "CREATE INDEX IF NOT EXISTS ix_avaliacoes_order ON avaliacoes(order_id)",
]


def carregar(origem: Path, banco: Path) -> None:
    faltando = [arq for arq in TABELAS.values() if not (origem / arq).exists()]
    if faltando:
        raise FileNotFoundError(
            f"Arquivos não encontrados em {origem}: {faltando}\n"
            "Rode antes: python scripts/baixar_dados.py"
        )

    banco.parent.mkdir(parents=True, exist_ok=True)
    if banco.exists():
        banco.unlink()  # recria do zero para o resultado ser sempre reproduzível

    with sqlite3.connect(banco) as con:
        for tabela, arquivo in TABELAS.items():
            df = pd.read_csv(origem / arquivo, dtype=TIPOS_TEXTO, encoding="utf-8-sig")
            df.to_sql(tabela, con, index=False)
            print(f"[ok] {tabela:<20} {len(df):>8,} linhas".replace(",", "."))

        pd.DataFrame(ESTADOS, columns=["uf", "nome_estado", "regiao"]).to_sql(
            "estados_regioes", con, index=False
        )
        print(f"[ok] {'estados_regioes':<20} {len(ESTADOS):>8} linhas")

        for sql in INDICES:
            con.execute(sql)
        con.commit()

    print(f"\nBanco criado em: {banco}")
    print("Próximo passo: python scripts/rodar_analises.py")


def main() -> int:
    parser = argparse.ArgumentParser(description="Carrega os CSVs da Olist no SQLite.")
    parser.add_argument("--origem", type=Path, default=RAIZ / "dados" / "brutos")
    parser.add_argument("--banco", type=Path, default=RAIZ / "dados" / "ecommerce.db")
    args = parser.parse_args()
    try:
        carregar(args.origem, args.banco)
    except FileNotFoundError as erro:
        print(f"[erro] {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
