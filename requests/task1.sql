SET search_path = food_delivery;

WITH cooking_times AS (
    SELECT
        h.order_id,
        MAX(h.changed_at) FILTER (WHERE s.status = 'ready') -
        MAX(h.changed_at) FILTER (WHERE s.status = 'cooking') AS cooking_time
    FROM order_status_history h
    JOIN statuses s ON s.id = h.status_id
    GROUP BY h.order_id
)
SELECT
    r.id AS restaurant_id,
    r.restaurant_name,
    AVG(ct.cooking_time) AS avg_cooking_time
FROM cooking_times ct
JOIN orders o ON o.order_id = ct.order_id
JOIN restaurants r ON r.id = o.restaurant_id
GROUP BY r.id, r.restaurant_name
HAVING AVG(ct.cooking_time) > INTERVAL '40 minutes'
ORDER BY avg_cooking_time DESC;