-- =============================================================================
-- 03 - PRAZO MÉDIO DE ENTREGA POR ESTADO
-- -----------------------------------------------------------------------------
-- Pergunta de negócio:
--   Quantos dias, em média, o cliente de cada estado espera entre a compra e a
--   entrega? Qual era o prazo prometido? Em quais estados a logística é mais lenta?
--
-- Regras adotadas:
--   * Somente pedidos 'delivered' com data de entrega preenchida.
--   * Prazo real = data de entrega ao cliente - data da compra (em dias).
--   * Prazo prometido = data estimada de entrega - data da compra (em dias).
--   * HAVING: só mostra estados com pelo menos 30 pedidos entregues, para não
--     tirar conclusão de amostra pequena (na base completa todos os 27 passam).
--
-- Técnicas: CTE, JOIN, GROUP BY, HAVING, julianday() para diferença de datas.
-- =============================================================================
WITH entregas AS (
    SELECT
        c.customer_state AS uf,
        julianday(p.order_delivered_customer_date) - julianday(p.order_purchase_timestamp) AS dias_entrega,
        julianday(p.order_estimated_delivery_date) - julianday(p.order_purchase_timestamp) AS dias_prometidos
    FROM pedidos AS p
    JOIN clientes AS c
        ON c.customer_id = p.customer_id
    WHERE p.order_status = 'delivered'
      AND p.order_delivered_customer_date IS NOT NULL
)
SELECT
    e.uf,
    er.nome_estado,
    er.regiao,
    COUNT(*)                                       AS pedidos_entregues,
    ROUND(AVG(e.dias_entrega), 1)                  AS prazo_medio_dias,
    ROUND(AVG(e.dias_prometidos), 1)               AS prazo_prometido_medio_dias,
    ROUND(AVG(e.dias_prometidos - e.dias_entrega), 1) AS folga_media_dias,
    ROUND(MAX(e.dias_entrega), 0)                  AS maior_prazo_dias
FROM entregas AS e
JOIN estados_regioes AS er
    ON er.uf = e.uf
GROUP BY e.uf, er.nome_estado, er.regiao
HAVING COUNT(*) >= 30
ORDER BY prazo_medio_dias DESC;
