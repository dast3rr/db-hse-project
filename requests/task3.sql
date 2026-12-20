SET search_path = food_delivery;

SELECT
    r.id AS restaurant_id,
    r.restaurant_name,
    d1.dish_id AS first_dish_id,
    d1.dish_name AS first_dish,
    d2.dish_id AS second_dish_id,
    d2.dish_name AS second_dish,
    COUNT(*) AS order_count
FROM order_dishes od1
JOIN order_dishes od2
    ON od1.order_id = od2.order_id
    AND od1.dish_id < od2.dish_id
JOIN dishes d1 ON d1.dish_id = od1.dish_id
JOIN dishes d2 ON d2.dish_id = od2.dish_id
JOIN restaurants r ON r.id = d1.restaurant_id
GROUP BY r.id, r.restaurant_name,
         d1.dish_id, d1.dish_name,
         d2.dish_id, d2.dish_name
ORDER BY order_count DESC;