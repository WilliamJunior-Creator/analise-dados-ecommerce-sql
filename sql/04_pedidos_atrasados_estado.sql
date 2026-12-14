-- =============================================================================
-- 04 - % DE PEDIDOS ATRASADOS POR ESTADO
-- -----------------------------------------------------------------------------
-- Pergunta de negócio:
--   Em quais estados a loja mais descumpre o prazo prometido ao cliente?
--   Onde a operação/logística deveria agir primeiro?
--
-- Regras adotadas:
--   * Somente pedidos 'delivered' com data de entrega preenchida.
--   * Atrasado = o DIA da entrega é posterior ao DIA estimado de entrega
--     (comparação por data, sem hora, porque a data estimada não tem horário).
--   * HAVING: só estados com pelo menos 30 pedidos entregues.
--   * Também mostra a posição de cada estado no ranking de atraso, a diferença
--     para a média nacional e quanto o estado pesa no total de atrasos do país
--     (um estado grande com % moderado pode gerar mais atrasos que um pequeno com % alto).
--
-- Técnicas: CTE, JOIN, CROSS JOIN, CASE, GROUP BY, HAVING, window functions (RANK e SUM OVER).
-- =============================================================================
WITH entregas AS (
    SELECT
        c.customer_state AS uf,
        CASE
            WHEN date(p.order_delivered_customer_date) > date(p.order_estimated_delivery_date) THEN 1
            ELSE 0
        END AS atrasado,
        CASE
            WHEN date(p.order_delivered_customer_date) > date(p.order_estimated_delivery_date)
            THEN julianday(date(p.order_delivered_customer_date)) - julianday(date(p.order_estimated_delivery_date))
        END AS dias_atraso   -- fica NULL quando o pedido chegou no prazo
    FROM pedidos AS p
    JOIN clientes AS c
        ON c.customer_id = p.customer_id
    WHERE p.order_status = 'delivered'
      AND p.order_delivered_customer_date IS NOT NULL
),
por_estado AS (
    SELECT
        uf,
        COUNT(*)                          AS pedidos_entregues,
        SUM(atrasado)                     AS pedidos_atrasados,
        ROUND(100.0 * AVG(atrasado), 1)   AS atrasados_pct,
        ROUND(AVG(dias_atraso), 1)        AS atraso_medio_quando_atrasa_dias
    FROM entregas
    GROUP BY uf
    HAVING COUNT(*) >= 30
),
nacional AS (
    SELECT ROUND(100.0 * AVG(atrasado), 1) AS atrasados_pct_brasil FROM entregas
)
SELECT
    RANK() OVER (ORDER BY pe.atrasados_pct DESC) AS posicao,
    pe.uf,
    er.nome_estado,
    er.regiao,
    pe.pedidos_entregues,
    pe.pedidos_atrasados,
    pe.atrasados_pct,
    n.atrasados_pct_brasil,
    ROUND(pe.atrasados_pct - n.atrasados_pct_brasil, 1) AS diferenca_vs_brasil_pp,
    pe.atraso_medio_quando_atrasa_dias,
    -- peso do estado: % dos pedidos entregues x % de todos os atrasos do país
    ROUND(100.0 * pe.pedidos_entregues / SUM(pe.pedidos_entregues) OVER (), 1) AS participacao_entregas_pct,
    ROUND(100.0 * pe.pedidos_atrasados / SUM(pe.pedidos_atrasados) OVER (), 1) AS participacao_atrasos_pct
FROM por_estado AS pe
JOIN estados_regioes AS er
    ON er.uf = pe.uf
CROSS JOIN nacional AS n
ORDER BY posicao;
