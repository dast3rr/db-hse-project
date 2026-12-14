BEGIN;

SET search_path = food_delivery;

CREATE OR REPLACE VIEW food_delivery.top_dishes AS
WITH dish_stats AS (
    SELECT
        od.restaurant_id,
        od.dish_id,
        COUNT(*) AS order_count,
        SUM(od.quantity) AS portion_count
    FROM order_dishes od
    JOIN order_status_history h
        ON h.restaurant_id = od.restaurant_id
        AND h.order_id = od.order_id
    JOIN statuses s ON s.id = h.status_id
    WHERE s.status = 'accepted'
        AND h.changed_at BETWEEN CURRENT_TIMESTAMP - INTERVAL '1 month'
                             AND CURRENT_TIMESTAMP
    GROUP BY od.restaurant_id, od.dish_id
),
ranked_dishes AS (
    SELECT
        ds.*,
        ROW_NUMBER() OVER (
            PARTITION BY ds.restaurant_id
            ORDER BY ds.order_count DESC, ds.portion_count DESC, ds.dish_id
        ) AS place
    FROM dish_stats ds
)
SELECT
    r.id AS restaurant_id,
    r.restaurant_name,
    rd.place,
    d.dish_id,
    d.dish_name,
    rd.order_count,
    rd.portion_count
FROM ranked_dishes rd
JOIN restaurants r ON r.id = rd.restaurant_id
JOIN dishes d
    ON d.restaurant_id = rd.restaurant_id
    AND d.dish_id = rd.dish_id
WHERE rd.place <= 3;

COMMIT;

SELECT *
FROM food_delivery.top_dishes
ORDER BY restaurant_id, place;