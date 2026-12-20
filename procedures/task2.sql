SET search_path = food_delivery;

CREATE OR REPLACE PROCEDURE food_delivery.assign_couriers(
    INOUT p_result refcursor DEFAULT 'assignments'
)
LANGUAGE plpgsql
SET search_path = food_delivery
AS $$
DECLARE
    v_now timestamptz;
    v_order record;
    v_courier_id integer;
    v_assigned food_delivery.orders%ROWTYPE;
    v_assignments food_delivery.orders[] := '{}';
BEGIN
    PERFORM pg_advisory_xact_lock(
        'food_delivery.orders'::regclass::oid::bigint
    );

    v_now := clock_timestamp();

    FOR v_order IN
        SELECT
            o.order_id,
            src.latitude,
            src.longitude,
            r.delivery_radius,
            111.2 * sqrt(
                power(src.latitude - dest.latitude, 2)
                + power(
                    (src.longitude - dest.longitude)
                    * cos(radians(
                        (src.latitude + dest.latitude) / 2
                    )),
                    2
                )
            ) AS distance_km
        FROM orders o
        JOIN restaurants r ON r.id = o.restaurant_id
        JOIN addresses src ON src.id = r.address_id
        JOIN addresses dest ON dest.id = o.address_id
        JOIN order_status_history h ON h.order_id = o.order_id
        JOIN statuses s ON s.id = h.status_id
        WHERE o.courier_id IS NULL
            AND s.status = 'accepted'
            AND h.changed_at <= v_now
            AND EXISTS (
                SELECT 1
                FROM order_dishes od
                WHERE od.order_id = o.order_id
            )
            AND NOT EXISTS (
                SELECT 1
                FROM order_status_history h2
                JOIN statuses s2 ON s2.id = h2.status_id
                WHERE h2.order_id = o.order_id
                    AND s2.status IN ('delivering', 'delivered')
            )
        ORDER BY h.changed_at, o.order_id
        FOR UPDATE OF o
    LOOP
        IF v_order.distance_km > v_order.delivery_radius THEN
            CONTINUE;
        END IF;

        WITH courier_stats AS (
            SELECT
                o.courier_id,
                COUNT(*) FILTER (
                    WHERE h.order_id IS NULL
                ) AS active_orders,
                AVG(cf.rating) FILTER (
                    WHERE h.order_id IS NOT NULL
                ) AS rating
            FROM orders o
            LEFT JOIN order_status_history h
                ON h.order_id = o.order_id
                AND h.status_id = (
                    SELECT id
                    FROM statuses
                    WHERE status = 'delivered'
                )
            LEFT JOIN courier_feedback cf
                ON cf.order_id = o.order_id
            WHERE o.courier_id IS NOT NULL
            GROUP BY o.courier_id
        ),
        candidates AS (
            SELECT
                c.id,
                111.2 * sqrt(
                    power(c.latitude - v_order.latitude, 2)
                    + power(
                        (c.longitude - v_order.longitude)
                        * cos(radians(
                            (c.latitude + v_order.latitude) / 2
                        )),
                        2
                    )
                ) AS pickup_km,
                COALESCE(st.active_orders, 0)::numeric
                    / c.max_active_orders AS load_ratio,
                COALESCE(st.rating, 4.5) AS rating
            FROM couriers c
            LEFT JOIN courier_stats st ON st.courier_id = c.id
            WHERE c.delivery_radius >= v_order.distance_km
                AND COALESCE(st.active_orders, 0) < c.max_active_orders
                AND EXISTS (
                    SELECT 1
                    FROM courier_shifts cs
                    WHERE cs.courier_id = c.id
                        AND cs.started_at <= v_now
                        AND (
                            cs.ended_at IS NULL
                            OR cs.ended_at > v_now
                        )
                )
        )
        SELECT id
        INTO v_courier_id
        FROM candidates
        ORDER BY pickup_km + 2 * load_ratio + (5 - rating), id
        LIMIT 1;

        IF NOT FOUND THEN
            CONTINUE;
        END IF;

        UPDATE orders
        SET courier_id = v_courier_id,
            assigned_at = v_now
        WHERE order_id = v_order.order_id
            AND courier_id IS NULL
        RETURNING * INTO v_assigned;

        IF FOUND THEN
            v_assignments := array_append(v_assignments, v_assigned);
        END IF;
    END LOOP;

    OPEN p_result FOR
        SELECT
            a.restaurant_id,
            r.restaurant_name,
            a.order_id,
            a.courier_id,
            c.courier_name,
            a.assigned_at
        FROM unnest(v_assignments) WITH ORDINALITY AS a
        JOIN restaurants r ON r.id = a.restaurant_id
        JOIN couriers c ON c.id = a.courier_id
        ORDER BY a.ordinality;
END;
$$;

BEGIN;

CALL food_delivery.assign_couriers();
FETCH ALL FROM assignments;

ROLLBACK;