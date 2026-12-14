BEGIN;

SET search_path = food_delivery;

CREATE OR REPLACE VIEW food_delivery.courier_efficiency AS
WITH delivery_times AS (
    SELECT
        h.restaurant_id,
        h.order_id,
        MAX(h.changed_at) FILTER (WHERE s.status = 'delivering') AS picked_up_at,
        MAX(h.changed_at) FILTER (WHERE s.status = 'delivered') AS delivered_at
    FROM order_status_history h
    JOIN statuses s ON s.id = h.status_id
    WHERE s.status IN ('delivering', 'delivered')
        AND h.changed_at <= CURRENT_TIMESTAMP
    GROUP BY h.restaurant_id, h.order_id
),
courier_stats AS (
    SELECT
        o.courier_id,
        COUNT(*) AS delivery_count,
        AVG(dt.delivered_at - dt.picked_up_at) AS avg_delivery_time,
        ROUND(AVG(cf.tips), 2) AS avg_tips,
        ROUND(AVG(COALESCE(cf.tips, 0)), 2) AS avg_tips_per_delivery
    FROM orders o
    JOIN delivery_times dt
        ON dt.restaurant_id = o.restaurant_id
        AND dt.order_id = o.order_id
    LEFT JOIN courier_feedback cf
        ON cf.restaurant_id = o.restaurant_id
        AND cf.order_id = o.order_id
    WHERE o.courier_id IS NOT NULL
        AND dt.delivered_at IS NOT NULL
    GROUP BY o.courier_id
),
work_hours AS (
    SELECT
        courier_id,
        SUM(EXTRACT(EPOCH FROM (
            LEAST(COALESCE(ended_at, CURRENT_TIMESTAMP), CURRENT_TIMESTAMP) - started_at
        )))::numeric / 3600.0 AS hours_worked
    FROM courier_shifts
    WHERE started_at < CURRENT_TIMESTAMP
    GROUP BY courier_id
)
SELECT
    c.id AS courier_id,
    c.courier_name,
    COALESCE(cs.delivery_count, 0) AS delivery_count,
    cs.avg_delivery_time,
    ROUND(COALESCE(wh.hours_worked, 0), 2) AS hours_worked,
    ROUND(COALESCE(cs.delivery_count, 0) / NULLIF(wh.hours_worked, 0), 2) AS orders_per_hour,
    cs.avg_tips,
    cs.avg_tips_per_delivery
FROM couriers c
LEFT JOIN courier_stats cs ON cs.courier_id = c.id
LEFT JOIN work_hours wh ON wh.courier_id = c.id;

COMMIT;

SELECT *
FROM food_delivery.courier_efficiency
ORDER BY orders_per_hour DESC NULLS LAST;