-- =============================================================================
-- EXTRA - BASE AGREGADA PARA O POWER BI
-- -----------------------------------------------------------------------------
-- Objetivo:
--   Gerar uma tabela "fato" enxuta (mês x estado x categoria) para o dashboard
--   do Power BI, permitindo filtrar por estado, região, categoria e mês sem
--   precisar subir a base bruta (~100 mil pedidos) para o repositório.
--
-- Regras adotadas:
--   * Pedidos 'canceled' e 'unavailable' ficam de fora.
--   * Cada pedido entra UMA vez, na sua "categoria principal" = categoria do item
--     mais caro do pedido (ROW_NUMBER). Assim a soma de pedidos não duplica.
--   * As colunas soma_* permitem calcular médias corretas no Power BI
--     (ex.: prazo médio = SUM(soma_dias_entrega) / SUM(pedidos_entregues)).
--
-- Técnicas: CTE, JOIN, LEFT JOIN, CASE, GROUP BY, window function (ROW_NUMBER).
-- =============================================================================
WITH item_rank AS (
    SELECT
        i.order_id,
        COALESCE(REPLACE(pr.product_category_name, '_', ' '), 'sem categoria') AS categoria,
        ROW_NUMBER() OVER (PARTITION BY i.order_id ORDER BY i.price DESC, i.order_item_id) AS rn
    FROM itens_pedido AS i
    JOIN produtos AS pr ON pr.product_id = i.product_id
),
totais_pedido AS (
    SELECT order_id, SUM(price) AS valor_produtos, SUM(freight_value) AS valor_frete
    FROM itens_pedido
    GROUP BY order_id
),
nota_pedido AS (
    SELECT order_id, AVG(review_score) AS nota
    FROM avaliacoes
    GROUP BY order_id
),
base AS (
    SELECT
        strftime('%Y-%m', p.order_purchase_timestamp) AS mes,
        c.customer_state AS uf,
        ir.categoria,
        tp.valor_produtos,
        tp.valor_frete,
        CASE WHEN p.order_status = 'delivered' AND p.order_delivered_customer_date IS NOT NULL
             THEN 1 ELSE 0 END AS entregue,
        CASE WHEN p.order_status = 'delivered'
              AND date(p.order_delivered_customer_date) > date(p.order_estimated_delivery_date)
             THEN 1 ELSE 0 END AS atrasado,
        CASE WHEN p.order_status = 'delivered' AND p.order_delivered_customer_date IS NOT NULL
             THEN julianday(p.order_delivered_customer_date) - julianday(p.order_purchase_timestamp)
        END AS dias_entrega,
        n.nota
    FROM pedidos AS p
    JOIN clientes AS c       ON c.customer_id = p.customer_id
    JOIN totais_pedido AS tp ON tp.order_id = p.order_id
    JOIN item_rank AS ir     ON ir.order_id = p.order_id AND ir.rn = 1
    LEFT JOIN nota_pedido AS n ON n.order_id = p.order_id
    WHERE p.order_status NOT IN ('canceled', 'unavailable')
)
SELECT
    b.mes,
    b.uf,
    er.nome_estado,
    er.regiao,
    b.categoria,
    COUNT(*)                                    AS pedidos,
    ROUND(SUM(b.valor_produtos), 2)             AS receita_produtos,
    ROUND(SUM(b.valor_frete), 2)                AS receita_frete,
    ROUND(SUM(b.valor_produtos + b.valor_frete), 2) AS faturamento,
    SUM(b.entregue)                             AS pedidos_entregues,
    SUM(b.atrasado)                             AS pedidos_atrasados,
    ROUND(COALESCE(SUM(b.dias_entrega), 0), 2)  AS soma_dias_entrega,
    COUNT(b.nota)                               AS pedidos_avaliados,
    ROUND(COALESCE(SUM(b.nota), 0), 2)          AS soma_notas
FROM base AS b
JOIN estados_regioes AS er ON er.uf = b.uf
GROUP BY b.mes, b.uf, er.nome_estado, er.regiao, b.categoria
ORDER BY b.mes, b.uf, b.categoria;
