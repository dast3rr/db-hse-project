SET search_path = food_delivery;

WITH courier_ratings AS (
    SELECT o.courier_id
    FROM orders o
    JOIN courier_feedback cf
        ON o.restaurant_id = cf.restaurant_id
        AND o.order_id = cf.order_id
    GROUP BY o.courier_id
    HAVING AVG(cf.rating) > 4.8
)
SELECT
    c.courier_name,
    COUNT(*) AS delivery_count
FROM couriers c
JOIN courier_ratings cr ON c.id = cr.courier_id
JOIN orders o ON c.id = o.courier_id
JOIN order_status_history h
    ON o.restaurant_id = h.restaurant_id
    AND o.order_id = h.order_id
JOIN statuses s ON s.id = h.status_id
WHERE s.status = 'delivered'
    AND h.changed_at BETWEEN CURRENT_TIMESTAMP - INTERVAL '1 month'
                         AND CURRENT_TIMESTAMP
GROUP BY c.id, c.courier_name
HAVING COUNT(*) > 50
ORDER BY delivery_count DESC;