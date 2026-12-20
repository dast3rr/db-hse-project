SET search_path = food_delivery;

WITH courier_ratings AS (
    SELECT
        o.courier_id,
        AVG(cf.rating) AS avg_rating
    FROM orders o
    JOIN courier_feedback cf ON cf.order_id = o.order_id
    WHERE o.courier_id IS NOT NULL
    GROUP BY o.courier_id
    HAVING AVG(cf.rating) > 4.8
)
SELECT
    c.id AS courier_id,
    c.courier_name,
    ROUND(cr.avg_rating, 2) AS avg_rating,
    COUNT(*) AS delivery_count
FROM courier_ratings cr
JOIN couriers c ON c.id = cr.courier_id
JOIN orders o ON o.courier_id = c.id
JOIN order_status_history h ON h.order_id = o.order_id
JOIN statuses s ON s.id = h.status_id
WHERE s.status = 'delivered'
    AND h.changed_at BETWEEN CURRENT_TIMESTAMP - INTERVAL '1 month'
                         AND CURRENT_TIMESTAMP
GROUP BY c.id, c.courier_name, cr.avg_rating
HAVING COUNT(*) > 50
ORDER BY delivery_count DESC;