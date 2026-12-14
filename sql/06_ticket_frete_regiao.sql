-- =============================================================================
-- 06 - TICKET MÉDIO E FRETE MÉDIO POR REGIÃO
-- -----------------------------------------------------------------------------
-- Pergunta de negócio:
--   Quanto cada cliente gasta por pedido em cada região do Brasil e quanto
--   paga de frete? Em que região o frete pesa mais no bolso do cliente?
--
-- Regras adotadas:
--   * Pedidos 'canceled' e 'unavailable' ficam de fora.
--   * Primeiro somamos tudo POR PEDIDO (um pedido pode ter vários itens);
--     depois tiramos a média por região.
--   * Ticket médio = média de (produtos + frete) por pedido.
--   * Frete sobre o ticket (%) = frete total / valor total, por região.
--   * Região conforme o IBGE, pela UF do cliente (tabela estados_regioes).
--
-- Técnicas: CTE, JOIN (3 tabelas), GROUP BY, window function (SUM OVER para participação).
-- =============================================================================
WITH totais_pedido AS (
    SELECT
        p.order_id,
        p.customer_id,
        SUM(i.price)          AS valor_produtos,
        SUM(i.freight_value)  AS valor_frete
    FROM pedidos AS p
    JOIN itens_pedido AS i
        ON i.order_id = p.order_id
    WHERE p.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY p.order_id, p.customer_id
)
SELECT
    er.regiao,
    COUNT(*)                                                         AS pedidos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS participacao_pedidos_pct,
    ROUND(SUM(tp.valor_produtos + tp.valor_frete), 2)                AS faturamento,
    ROUND(100.0 * SUM(tp.valor_produtos + tp.valor_frete)
          / SUM(SUM(tp.valor_produtos + tp.valor_frete)) OVER (), 1) AS participacao_faturamento_pct,
    ROUND(AVG(tp.valor_produtos + tp.valor_frete), 2)                AS ticket_medio,
    ROUND(AVG(tp.valor_produtos), 2)                                 AS valor_medio_produtos,
    ROUND(AVG(tp.valor_frete), 2)                                    AS frete_medio,
    ROUND(100.0 * SUM(tp.valor_frete)
          / SUM(tp.valor_produtos + tp.valor_frete), 1)              AS frete_sobre_ticket_pct
FROM totais_pedido AS tp
JOIN clientes AS c
    ON c.customer_id = tp.customer_id
JOIN estados_regioes AS er
    ON er.uf = c.customer_state
GROUP BY er.regiao
ORDER BY frete_sobre_ticket_pct DESC;
