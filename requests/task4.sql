SET search_path = food_delivery;

WITH delivery_times AS (
    SELECT
        h.restaurant_id,
        h.order_id,
        MAX(h.changed_at) FILTER (WHERE s.status = 'delivered') -
        MAX(h.changed_at) FILTER (WHERE s.status = 'delivering') AS delivery_time
    FROM order_status_history h
    JOIN statuses s ON s.id = h.status_id
    GROUP BY h.restaurant_id, h.order_id
)
SELECT
    d.district_name,
    AVG(dt.delivery_time) AS avg_delivery_time
FROM delivery_times dt
JOIN orders o
    ON dt.restaurant_id = o.restaurant_id
    AND dt.order_id = o.order_id
JOIN addresses a ON o.address_id = a.id
JOIN districts d ON a.district_id = d.id
GROUP BY d.id, d.district_name
HAVING AVG(dt.delivery_time) > INTERVAL '60 minutes'
ORDER BY avg_delivery_time DESC;