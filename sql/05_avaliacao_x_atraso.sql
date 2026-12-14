-- =============================================================================
-- 05 - NOTA MÉDIA DE AVALIAÇÃO x ATRASO NA ENTREGA
-- -----------------------------------------------------------------------------
-- Pergunta de negócio:
--   O atraso na entrega derruba a satisfação do cliente? Quanto a nota cai
--   conforme o atraso aumenta? Isso justifica investir em logística?
--
-- Regras adotadas:
--   * Somente pedidos 'delivered' com data de entrega e com avaliação.
--   * Alguns pedidos têm mais de uma avaliação: primeiro tiramos a média por
--     pedido (CTE nota_pedido) para não contar o mesmo pedido duas vezes.
--   * Faixas de atraso calculadas por DATA (entrega x data estimada).
--   * "Nota ruim" = nota 1 ou 2 (de 1 a 5).
--
-- Técnicas: CTE (3 níveis), JOIN, CASE (faixas), GROUP BY, window function (SUM OVER).
-- =============================================================================
WITH nota_pedido AS (
    SELECT
        order_id,
        AVG(review_score) AS nota
    FROM avaliacoes
    GROUP BY order_id
),
entregas AS (
    SELECT
        p.order_id,
        julianday(date(p.order_delivered_customer_date))
          - julianday(date(p.order_estimated_delivery_date)) AS dias_vs_prazo,
        n.nota
    FROM pedidos AS p
    JOIN nota_pedido AS n
        ON n.order_id = p.order_id
    WHERE p.order_status = 'delivered'
      AND p.order_delivered_customer_date IS NOT NULL
),
faixas AS (
    SELECT
        CASE
            WHEN dias_vs_prazo <= 0  THEN '1. No prazo ou antes'
            WHEN dias_vs_prazo <= 3  THEN '2. Atraso de 1 a 3 dias'
            WHEN dias_vs_prazo <= 7  THEN '3. Atraso de 4 a 7 dias'
            WHEN dias_vs_prazo <= 14 THEN '4. Atraso de 8 a 14 dias'
            ELSE                          '5. Atraso de 15+ dias'
        END AS faixa_atraso,
        nota
    FROM entregas
)
SELECT
    faixa_atraso,
    COUNT(*)                                                         AS pedidos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS participacao_pedidos_pct,
    ROUND(AVG(nota), 2)                                              AS nota_media,
    ROUND(100.0 * AVG(CASE WHEN nota <= 2 THEN 1 ELSE 0 END), 1)     AS notas_ruins_1_2_pct,
    ROUND(100.0 * AVG(CASE WHEN nota = 5 THEN 1 ELSE 0 END), 1)      AS notas_5_pct,
    SUM(CASE WHEN nota <= 2 THEN 1 ELSE 0 END)                       AS notas_ruins_1_2,
    -- de todas as notas ruins da loja, quantas % vieram desta faixa
    ROUND(100.0 * SUM(CASE WHEN nota <= 2 THEN 1 ELSE 0 END)
          / SUM(SUM(CASE WHEN nota <= 2 THEN 1 ELSE 0 END)) OVER (), 1) AS participacao_notas_ruins_pct
FROM faixas
GROUP BY faixa_atraso
ORDER BY faixa_atraso;
