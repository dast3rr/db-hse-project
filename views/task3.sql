BEGIN;

SET search_path = food_delivery;

CREATE OR REPLACE VIEW food_delivery.optimal_order_time AS
WITH order_times AS (
    SELECT
        o.restaurant_id,
        o.order_id,
        o.courier_id,
        o.assigned_at,
        MAX(h.changed_at) FILTER (WHERE s.status = 'accepted') AS accepted_at,
        MAX(h.changed_at) FILTER (WHERE s.status = 'cooking') AS cooking_at,
        MAX(h.changed_at) FILTER (WHERE s.status = 'ready') AS ready_at,
        MAX(h.changed_at) FILTER (WHERE s.status = 'delivering') AS picked_up_at,
        MAX(h.changed_at) FILTER (WHERE s.status = 'delivered') AS delivered_at
    FROM orders o
    JOIN order_status_history h
        ON h.restaurant_id = o.restaurant_id
        AND h.order_id = o.order_id
    JOIN statuses s ON s.id = h.status_id
    WHERE o.assigned_at IS NOT NULL
        AND h.changed_at <= CURRENT_TIMESTAMP
    GROUP BY o.restaurant_id, o.order_id, o.courier_id, o.assigned_at
),
courier_load AS (
    SELECT
        t.restaurant_id,
        t.order_id,
        COUNT(other.order_id) AS other_active_orders
    FROM order_times t
    LEFT JOIN order_times other
        ON other.courier_id = t.courier_id
        AND (other.restaurant_id, other.order_id) <> (t.restaurant_id, t.order_id)
        AND other.assigned_at <= t.assigned_at
        AND (other.delivered_at IS NULL OR other.delivered_at > t.assigned_at)
    WHERE t.delivered_at IS NOT NULL
    GROUP BY t.restaurant_id, t.order_id
),
hourly_stats AS (
    SELECT
        t.restaurant_id,
        DATE_TRUNC('hour', t.accepted_at AT TIME ZONE 'Europe/Moscow')::time AS hour_start,
        COUNT(*) AS order_count,
        AVG(t.delivered_at - t.accepted_at) AS avg_total_time,
        AVG(t.cooking_at - t.accepted_at) AS avg_kitchen_wait,
        AVG(t.ready_at - t.cooking_at) AS avg_cooking_time,
        AVG(t.picked_up_at - t.ready_at) AS avg_pickup_wait,
        AVG(t.delivered_at - t.picked_up_at) AS avg_delivery_time,
        AVG(cl.other_active_orders) AS avg_other_orders
    FROM order_times t
    JOIN courier_load cl
        ON cl.restaurant_id = t.restaurant_id
        AND cl.order_id = t.order_id
    WHERE t.accepted_at <= t.cooking_at
        AND t.cooking_at <= t.ready_at
        AND t.ready_at <= t.picked_up_at
        AND t.picked_up_at <= t.delivered_at
        AND t.assigned_at BETWEEN t.accepted_at AND t.picked_up_at
    GROUP BY t.restaurant_id, hour_start
),
ranked_hours AS (
    SELECT
        hs.*,
        ROW_NUMBER() OVER (
            PARTITION BY hs.restaurant_id
            ORDER BY hs.avg_total_time, hs.avg_other_orders, hs.order_count DESC, hs.hour_start
        ) AS place
    FROM hourly_stats hs
)
SELECT
    r.id AS restaurant_id,
    r.restaurant_name,
    rh.hour_start,
    rh.hour_start + INTERVAL '1 hour' AS hour_end,
    rh.order_count,
    rh.avg_total_time,
    rh.avg_kitchen_wait,
    rh.avg_cooking_time,
    rh.avg_pickup_wait,
    rh.avg_delivery_time,
    ROUND(rh.avg_other_orders, 2) AS avg_other_orders
FROM restaurants r
LEFT JOIN ranked_hours rh ON rh.restaurant_id = r.id AND rh.place = 1;

COMMIT;

SELECT *
FROM food_delivery.optimal_order_time
ORDER BY restaurant_id;