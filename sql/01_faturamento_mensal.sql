-- =============================================================================
-- 01 - FATURAMENTO MENSAL
-- -----------------------------------------------------------------------------
-- Pergunta de negócio:
--   Quanto a loja faturou por mês? O faturamento está crescendo? Quanto cresceu
--   em relação ao mês anterior e quanto já acumulou no período?
--
-- Regras adotadas:
--   * Faturamento = soma de price (valor dos produtos) + freight_value (frete)
--     de cada item vendido.
--   * Pedidos 'canceled' (cancelado) e 'unavailable' (indisponível) ficam de fora,
--     porque não geraram receita.
--   * Período: jan/2017 a ago/2018. Os meses de 2016 e set-out/2018 têm pouquíssimos
--     pedidos na base (início e fim da extração) e distorceriam a tendência.
--
-- Técnicas: CTE, JOIN, GROUP BY, window functions (LAG e SUM OVER).
-- =============================================================================
WITH itens_validos AS (
    SELECT
        strftime('%Y-%m', p.order_purchase_timestamp) AS mes,
        p.order_id,
        i.price,
        i.freight_value
    FROM pedidos AS p
    JOIN itens_pedido AS i
        ON i.order_id = p.order_id
    WHERE p.order_status NOT IN ('canceled', 'unavailable')
      AND p.order_purchase_timestamp >= '2017-01-01'
      AND p.order_purchase_timestamp <  '2018-09-01'
),
por_mes AS (
    SELECT
        mes,
        COUNT(DISTINCT order_id)              AS pedidos,
        ROUND(SUM(price), 2)                  AS receita_produtos,
        ROUND(SUM(freight_value), 2)          AS receita_frete,
        ROUND(SUM(price + freight_value), 2)  AS faturamento
    FROM itens_validos
    GROUP BY mes
)
SELECT
    mes,
    pedidos,
    receita_produtos,
    receita_frete,
    faturamento,
    -- crescimento em % sobre o mês anterior (o primeiro mês fica vazio)
    ROUND(
        100.0 * (faturamento - LAG(faturamento) OVER (ORDER BY mes))
        / LAG(faturamento) OVER (ORDER BY mes), 1
    ) AS variacao_mes_anterior_pct,
    -- faturamento acumulado desde o início do período
    ROUND(SUM(faturamento) OVER (ORDER BY mes ROWS UNBOUNDED PRECEDING), 2) AS faturamento_acumulado
FROM por_mes
ORDER BY mes;
