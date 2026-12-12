SET search_path = food_delivery;

WITH cooking_times AS (
    SELECT
        h.restaurant_id,
        h.order_id,
        MAX(h.changed_at) FILTER (WHERE s.status = 'ready') -
        MAX(h.changed_at) FILTER (WHERE s.status = 'cooking') AS cooking_time
    FROM order_status_history h
    JOIN statuses s ON s.id = h.status_id
    GROUP BY h.restaurant_id, h.order_id
)
SELECT
    r.restaurant_name,
    AVG(ct.cooking_time) AS avg_cooking_time
FROM restaurants r
JOIN cooking_times ct ON r.id = ct.restaurant_id
GROUP BY r.id, r.restaurant_name
HAVING AVG(ct.cooking_time) > INTERVAL '40 minutes'
ORDER BY avg_cooking_time DESC;