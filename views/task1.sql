SET search_path = food_delivery;

CREATE OR REPLACE VIEW food_delivery.top_dishes AS
WITH dish_stats AS (
    SELECT
        od.dish_id,
        COUNT(*) AS order_count,
        SUM(od.quantity) AS portion_count
    FROM order_dishes od
    JOIN order_status_history h ON h.order_id = od.order_id
    JOIN statuses s ON s.id = h.status_id
    WHERE s.status = 'accepted'
        AND h.changed_at BETWEEN CURRENT_TIMESTAMP - INTERVAL '1 month'
                             AND CURRENT_TIMESTAMP
    GROUP BY od.dish_id
),
ranked_dishes AS (
    SELECT
        d.restaurant_id,
        d.dish_name,
        ds.*,
        ROW_NUMBER() OVER (
            PARTITION BY d.restaurant_id
            ORDER BY ds.order_count DESC, ds.portion_count DESC, ds.dish_id
        ) AS place
    FROM dish_stats ds
    JOIN dishes d ON d.dish_id = ds.dish_id
)
SELECT
    r.id AS restaurant_id,
    r.restaurant_name,
    rd.place,
    rd.dish_id,
    rd.dish_name,
    rd.order_count,
    rd.portion_count
FROM ranked_dishes rd
JOIN restaurants r ON r.id = rd.restaurant_id
WHERE rd.place <= 3;

SELECT *
FROM food_delivery.top_dishes
ORDER BY restaurant_id, place;