-- =============================================================================
-- 02 - TOP 10 CATEGORIAS POR RECEITA
-- -----------------------------------------------------------------------------
-- Pergunta de negócio:
--   Quais categorias de produto mais trazem dinheiro para a loja e quanto cada
--   uma representa do total? Onde vale concentrar estoque, campanhas e atenção
--   da operação?
--
-- Regras adotadas:
--   * Receita = soma de price (só produto, sem frete).
--   * Pedidos 'canceled' e 'unavailable' ficam de fora.
--   * Período completo da base (set/2016 a out/2018).
--   * Produto sem categoria cadastrada aparece como 'sem categoria'.
--   * A participação (%) é calculada sobre a receita de TODAS as categorias,
--     não só das 10 primeiras.
--
-- Técnicas: CTE, JOIN (4 tabelas), LEFT JOIN, CASE/COALESCE, GROUP BY,
--           window functions (RANK e SUM OVER).
-- =============================================================================
WITH receita_categoria AS (
    SELECT
        COALESCE(REPLACE(pr.product_category_name, '_', ' '), 'sem categoria') AS categoria,
        COALESCE(t.product_category_name_english, '-')                         AS categoria_ingles,
        COUNT(DISTINCT i.order_id)  AS pedidos,
        COUNT(*)                    AS itens_vendidos,
        SUM(i.price)                AS receita
    FROM itens_pedido AS i
    JOIN pedidos AS p
        ON p.order_id = i.order_id
    JOIN produtos AS pr
        ON pr.product_id = i.product_id
    LEFT JOIN traducao_categorias AS t
        ON t.product_category_name = pr.product_category_name
    WHERE p.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY 1, 2
),
ranking AS (
    SELECT
        RANK() OVER (ORDER BY receita DESC)               AS posicao,
        categoria,
        categoria_ingles,
        pedidos,
        itens_vendidos,
        ROUND(receita, 2)                                 AS receita,
        ROUND(receita / itens_vendidos, 2)                AS preco_medio_item,
        ROUND(100.0 * receita / SUM(receita) OVER (), 2)  AS participacao_pct
    FROM receita_categoria
)
SELECT
    posicao,
    categoria,
    categoria_ingles,
    pedidos,
    itens_vendidos,
    receita,
    preco_medio_item,
    participacao_pct,
    -- quanto as categorias até esta posição somam juntas (curva ABC)
    ROUND(SUM(participacao_pct) OVER (ORDER BY posicao), 2) AS participacao_acumulada_pct
FROM ranking
WHERE posicao <= 10
ORDER BY posicao;
