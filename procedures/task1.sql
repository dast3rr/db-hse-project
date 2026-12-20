SET search_path = food_delivery;

CREATE OR REPLACE PROCEDURE food_delivery.check_order(
    IN p_restaurant_id integer,
    IN p_address_id bigint,
    IN p_dish_ids integer[],
    INOUT p_result text DEFAULT NULL
)
LANGUAGE plpgsql
SET search_path = food_delivery
AS $$
DECLARE
    v_now timestamptz := statement_timestamp();
    v_local timestamp := v_now AT TIME ZONE 'Europe/Moscow';
    v_restaurant record;
    v_address record;
    v_distance double precision;
    v_missing integer;
BEGIN
    SELECT r.delivery_radius, a.latitude, a.longitude
    INTO v_restaurant
    FROM restaurants r
    JOIN addresses a ON a.id = r.address_id
    WHERE r.id = p_restaurant_id;

    IF NOT FOUND THEN
        p_result := 'Ресторан не найден';
        RETURN;
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM restaurant_schedule rs
        CROSS JOIN (
            VALUES (v_local::date), (v_local::date - 1)
        ) AS days(work_date)
        WHERE rs.restaurant_id = p_restaurant_id
            AND rs.day_of_week = EXTRACT(ISODOW FROM days.work_date)
            AND v_local >= days.work_date + rs.opening_time
            AND v_local < days.work_date + rs.closing_time
                + CASE WHEN rs.closing_time <= rs.opening_time
                       THEN INTERVAL '1 day'
                       ELSE INTERVAL '0 days'
                  END
    ) THEN
        p_result := 'Ресторан закрыт';
        RETURN;
    END IF;

    IF p_dish_ids IS NULL OR cardinality(p_dish_ids) = 0 THEN
        p_result := 'В заказе нет блюд';
        RETURN;
    END IF;

    SELECT item.dish_id
    INTO v_missing
    FROM unnest(p_dish_ids) AS item(dish_id)
    LEFT JOIN dishes d ON d.dish_id = item.dish_id
    WHERE d.is_available IS NOT TRUE
        OR d.restaurant_id <> p_restaurant_id
    ORDER BY item.dish_id NULLS FIRST
    LIMIT 1;

    IF FOUND THEN
        p_result := CASE
            WHEN v_missing IS NULL THEN 'Не указан номер блюда'
            ELSE format(
                'Блюдо №%s отсутствует в меню ресторана или недоступно',
                v_missing
            )
        END;
        RETURN;
    END IF;

    SELECT latitude, longitude
    INTO v_address
    FROM addresses
    WHERE id = p_address_id;

    IF NOT FOUND THEN
        p_result := 'Адрес доставки не найден';
        RETURN;
    END IF;

    v_distance := 111.2 * sqrt(
        power(v_restaurant.latitude - v_address.latitude, 2)
        + power(
            (v_restaurant.longitude - v_address.longitude)
            * cos(radians(
                (v_restaurant.latitude + v_address.latitude) / 2
            )),
            2
        )
    );

    IF v_distance > v_restaurant.delivery_radius THEN
        p_result := 'Адрес вне зоны доставки ресторана';
        RETURN;
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM couriers c
        WHERE c.delivery_radius >= v_distance
            AND EXISTS (
                SELECT 1
                FROM courier_shifts cs
                WHERE cs.courier_id = c.id
                    AND cs.started_at <= v_now
                    AND (cs.ended_at IS NULL OR cs.ended_at > v_now)
            )
            AND c.max_active_orders > (
                SELECT COUNT(*)
                FROM orders o
                WHERE o.courier_id = c.id
                    AND NOT EXISTS (
                        SELECT 1
                        FROM order_status_history h
                        JOIN statuses s ON s.id = h.status_id
                        WHERE h.order_id = o.order_id
                            AND s.status = 'delivered'
                    )
            )
    ) THEN
        p_result := 'Нет свободного курьера на смене с подходящим радиусом доставки';
        RETURN;
    END IF;

    p_result := 'Можно заказать';
END;
$$;

CALL food_delivery.check_order(1, 4, ARRAY[1, 2, 3]); -- Можно заказать

CALL food_delivery.check_order(1, 904, ARRAY[1, 2, 3]); -- Нельзя