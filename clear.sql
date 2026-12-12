BEGIN;

TRUNCATE TABLE
    food_delivery.courier_feedback,
    food_delivery.order_status_history,
    food_delivery.order_dishes,
    food_delivery.orders,
    food_delivery.courier_shifts,
    food_delivery.couriers,
    food_delivery.dish_ingredients,
    food_delivery.dishes,
    food_delivery.restaurant_schedule,
    food_delivery.restaurants,
    food_delivery.addresses,
    food_delivery.districts,
    food_delivery.transport_types,
    food_delivery.ingredients,
    food_delivery.dish_categories,
    food_delivery.cuisine_types
RESTART IDENTITY RESTRICT;

COMMIT;
