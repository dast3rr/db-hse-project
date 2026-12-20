SET search_path = food_delivery;

WITH delivery_times AS (
    SELECT
        h.order_id,
        MAX(h.changed_at) FILTER (WHERE s.status = 'delivered') -
        MAX(h.changed_at) FILTER (WHERE s.status = 'delivering') AS delivery_time
    FROM order_status_history h
    JOIN statuses s ON s.id = h.status_id
    GROUP BY h.order_id
)
SELECT
    d.id AS district_id,
    d.district_name,
    AVG(dt.delivery_time) AS avg_delivery_time
FROM delivery_times dt
JOIN orders o ON o.order_id = dt.order_id
JOIN addresses a ON a.id = o.address_id
JOIN districts d ON d.id = a.district_id
GROUP BY d.id, d.district_name
HAVING AVG(dt.delivery_time) > INTERVAL '60 minutes'
ORDER BY avg_delivery_time DESC;