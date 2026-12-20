import argparse
import calendar
import math
import random
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path


MSK = timezone(timedelta(hours=3))
MINUTE = timedelta(minutes=1)
HOUR = timedelta(hours=1)
DAY = timedelta(days=1)
STAGES = ("accepted", "cooking", "ready", "delivering", "delivered")

DISTRICTS = [
    ("Центральный", 59.9340, 30.3550, 1.25, "Невский проспект|Литейный проспект|улица Марата|улица Восстания|улица Некрасова"),
    ("Приморский", 60.0060, 30.2570, 1.15, "Комендантский проспект|Богатырский проспект|улица Оптиков|улица Савушкина|Туристская улица"),
    ("Выборгский", 60.0340, 30.3260, 1.08, "проспект Энгельса|улица Есенина|проспект Тореза|улица Сикейроса|проспект Луначарского"),
    ("Калининский", 60.0120, 30.3950, 1.10, "Гражданский проспект|проспект Науки|улица Верности|улица Бутлерова|Светлановский проспект"),
    ("Красногвардейский", 59.9580, 30.4460, 1.40, "проспект Энергетиков|проспект Металлистов|Якорная улица|Среднеохтинский проспект|Индустриальный проспект"),
    ("Невский", 59.9020, 30.4810, 1.85, "улица Дыбенко|проспект Большевиков|Дальневосточный проспект|улица Коллонтай|Октябрьская набережная"),
    ("Фрунзенский", 59.8640, 30.3880, 1.12, "Бухарестская улица|Софийская улица|Пражская улица|улица Белы Куна|улица Турку"),
    ("Московский", 59.8580, 30.3220, 1.06, "Московский проспект|Варшавская улица|улица Типанова|улица Ленсовета|улица Фрунзе"),
    ("Кировский", 59.8650, 30.2580, 1.20, "проспект Стачек|улица Зины Портновой|Ленинский проспект|улица Маршала Говорова|Дачный проспект"),
    ("Красносельский", 59.8420, 30.1530, 1.95, "Петергофское шоссе|улица Маршала Захарова|улица Доблести|улица Адмирала Трибуца|проспект Кузнецова"),
]

RESTAURANTS = [
    "Тесто на Фонтанке", "Сакура у моста", "Северная ложка",
    "Балтийский гриль", "Тёплый дворик", "Вок и волна",
    "Дача на Севере", "Терракота", "Рисовый сад",
    "Вок на углу", "Пятый гриль", "Лаваш и мята",
    "Клён и рис", "Охтинская печь", "Три равиоли",
    "Кинза у Невы", "Красный вок", "Берег бургеров",
    "Старая мельница", "Дворик пасты", "Море риса",
    "Чугун и дым", "Сливовый соус", "Кавказский дом",
    "Уголок Тосканы", "Тёплые роллы", "Самовар у парка",
    "Белая лепёшка", "Медный гриль", "Лапша на закате",
]
CUISINES = ["Итальянская", "Японская", "Русская", "Американская", "Грузинская", "Китайская"]
CUISINE_IDS = [1,2,3, 4,5,6, 3,1,2, 6,4,5, 2,3,1, 5,6,4, 3,1,2, 4,6,5, 1,2,3, 5,4,6]
CATEGORIES = ["Основное блюдо", "Закуска", "Десерт", "Напиток"]
TRANSPORT = ["Пешком", "Велосипед", "Автомобиль"]
FIRST = "Артём Иван Дмитрий Максим Николай Андрей Олег Алексей Кирилл Илья Роман Егор Антон Сергей Павел Михаил Денис Глеб Никита Тимур".split()
LAST = "Иванов Петров Соколов Васильев Семёнов Смирнов Волков Фёдоров Орлов Морозов Кузнецов Громов Зайцев Макаров Попов Белов Павлов Лебедев Власов Крылов".split()

MENUS = [
    """
Маргарита|490|410|Тесто,Моцарелла,Томаты,Базилик,Орегано
Пепперони|590|440|Тесто,Пепперони,Моцарелла,Томатный соус
Четыре сыра|640|420|Тесто,Пармезан,Горгонзола,Моцарелла,Чеддер
Пицца с ветчиной|540|410|Тесто,Ветчина,Шампиньоны,Моцарелла
Карбонара|520|320|Спагетти,Бекон,Яйцо,Пармезан,Чёрный перец
Паста с лососем|730|310|Фетучини,Лосось,Сливки,Укроп
Паста песто|480|300|Пенне,Соус песто,Пармезан,Кедровый орех
Лазанья|600|340|Листы лазаньи,Говядина,Соус бешамель,Томаты
Ризотто грибное|540|310|Рис арборио,Белые грибы,Пармезан,Сливочное масло
Равиоли со шпинатом|530|280|Тесто,Рикотта,Шпинат
Ньокки с сыром|460|280|Картофель,Мука,Горгонзола
Пицца с грушей|660|420|Тесто,Груша,Горгонзола,Мёд
""",
    """
Филадельфия|650|260|Рис,Нори,Лосось,Сливочный сыр,Огурец
Калифорния|530|245|Рис,Нори,Краб,Авокадо,Икра тобико
Ролл с угрём|620|250|Рис,Нори,Угорь,Кунжут,Соус унаги
Ролл с тунцом|480|210|Рис,Нори,Тунец,Огурец,Васаби
Темпура с креветкой|570|245|Рис,Нори,Креветки,Кляр
Сяке маки|340|150|Рис,Нори,Лосось
Удон с курицей|480|340|Удон,Курица,Соус терияки,Морковь
Рамен со свининой|590|470|Лапша рамен,Свинина,Яйцо,Бульон,Зелёный лук,Мисо-паста
Поке с тунцом|630|330|Рис,Тунец,Эдамаме,Авокадо,Соус понзу
Гёдза с креветкой|450|230|Тесто,Креветки,Капуста,Имбирь
Курица терияки|470|320|Курица,Рис,Соус терияки,Кунжут
Соба с грибами|460|320|Соба,Шиитаке,Соевый соус,Перец сладкий
""",
    """
Пельмени домашние|420|310|Тесто,Говядина,Свинина,Лук,Сметана
Борщ со сметаной|360|390|Говядина,Свёкла,Капуста,Картофель,Сметана,Петрушка
Бефстроганов с пюре|620|350|Говядина,Картофель,Сливки,Лук
Котлета с гречкой|410|330|Курица,Хлеб,Гречка,Сливочное масло
Солянка|390|380|Бульон,Колбаса,Лимон,Маслины,Солёный огурец
Блины с мясом|340|240|Мука,Молоко,Яйцо,Говядина
Вареники с картофелем|330|290|Тесто,Картофель,Лук
Уха из судака|430|380|Судак,Картофель,Морковь,Укроп,Лавровый лист
Голубцы|450|310|Капуста,Рис,Говядина,Сметана
Жаркое в горшочке|530|370|Свинина,Картофель,Белые грибы,Лук
Щи из квашеной капусты|350|390|Квашеная капуста,Морковь,Бульон
Драники со сметаной|320|260|Картофель,Яйцо,Мука,Сметана
""",
    """
Чизбургер|460|310|Булочка,Говядина,Чеддер,Солёный огурец,Кетчуп
Двойной бургер|650|430|Булочка,Говядина,Чеддер,Бекон,Соус барбекю
Чикенбургер|420|300|Булочка,Курица,Салат айсберг,Майонез
Крылышки BBQ|510|350|Куриные крылья,Соус барбекю,Паприка,Копчёная соль
Клаб-сэндвич|440|290|Тостовый хлеб,Индейка,Бекон,Томаты
Рёбра в глазури|790|430|Свиные рёбра,Мёд,Соус барбекю
Мак-н-чиз|410|310|Макароны,Чеддер,Молоко,Мука
Хот-дог|320|240|Булочка,Сосиска,Горчица,Кетчуп,Жареный лук
Бургер с грибами|560|340|Булочка,Говядина,Шампиньоны,Сырный соус
Сэндвич с тунцом|390|260|Тостовый хлеб,Тунец,Огурец,Майонез
Стейк с картофелем|990|390|Говядина,Картофель,Розмарин
Бургер с халапеньо|530|340|Булочка,Говядина,Халапеньо,Чеддер,Соус чили
""",
    """
Хачапури по-аджарски|520|390|Тесто,Сулугуни,Яйцо,Сливочное масло
Хинкали с говядиной|490|360|Тесто,Говядина,Лук,Кинза
Шашлык из свинины|610|310|Свинина,Лук,Лаваш,Соус сацебели
Чахохбили|540|350|Курица,Томаты,Лук,Кинза
Харчо|460|390|Говядина,Рис,Ткемали,Хмели-сунели,Кориандр
Лобио|410|300|Красная фасоль,Кинза,Грецкий орех,Лук,Гранат
Чкмерули|670|390|Курица,Чеснок,Сливки,Кинза
Оджахури|570|370|Свинина,Картофель,Лук,Перец сладкий
Хачапури по-мегрельски|580|420|Тесто,Сулугуни,Имеретинский сыр
Кубдари|620|390|Тесто,Говядина,Лук,Зира
Хинкали с сыром|450|340|Тесто,Сулугуни,Имеретинский сыр
Люля-кебаб|650|320|Баранина,Лук,Кинза,Лаваш
""",
    """
Курица в кисло-сладком соусе|480|350|Курица,Ананас,Перец сладкий,Кисло-сладкий соус
Лапша с говядиной|520|360|Яичная лапша,Говядина,Соевый соус,Морковь
Жареный рис с креветками|530|330|Рис,Креветки,Яйцо,Зелёный лук
Курица гунбао|510|350|Курица,Арахис,Перец чили,Сычуаньский перец
Свинина по-китайски|550|340|Свинина,Кляр,Кисло-сладкий соус
Говядина с брокколи|590|320|Говядина,Брокколи,Устричный соус
Утка с рисом|710|350|Утка,Рис,Соус хойсин,Огурец,Бадьян
Фунчоза с овощами|390|310|Фунчоза,Морковь,Перец сладкий,Кунжутное масло
Баоцзы со свининой|430|280|Тесто,Свинина,Имбирь,Лук
Тофу по-сычуаньски|440|320|Тофу,Перец чили,Чеснок,Соевый соус
Димсамы с креветками|490|240|Рисовая мука,Креветки,Бамбук
Лапша с уткой|620|360|Яичная лапша,Утка,Грибы муэр,Соус хойсин
""",
]

EXTRAS = """
Картофель фри|190|150|Картофель,Растительное масло,Соль
Салат с курицей|330|210|Курица,Салат айсберг,Томаты,Сухарики,Соус цезарь
Овощной салат|250|190|Томаты,Огурец,Красный лук,Оливковое масло
Луковые кольца|230|160|Лук,Кляр,Растительное масло
Чесночные гренки|190|160|Ржаной хлеб,Чеснок,Соль
Сырные палочки|290|180|Моцарелла,Панировочные сухари,Яйцо
Чизкейк|290|140|Сливочный сыр,Печенье,Сахар,Сливочное масло
Шоколадный брауни|260|130|Шоколад,Мука,Яйцо,Какао
Медовик|250|150|Мёд,Мука,Сметана,Сахар
Вишнёвый пирог|240|160|Вишня,Тесто,Сахар
Кола|150|330|Газированная вода,Карамель,Сахар
Клюквенный морс|140|350|Клюква,Вода,Сахар
Лимонад|190|400|Газированная вода,Лимон,Мята,Сахар
Холодный чай|160|350|Чёрный чай,Лимон,Вода
Апельсиновый сок|180|300|Апельсин
"""

SHIFTS = [(6, 16), (9, 19), (10, 21), (12, 23), None,
          (13, 24), (15, 25), (16, 27), (21, 31), None]
DEMAND = [2, 1, 1, 1, 1, 1, 1, 2, 4, 7, 10, 14,
          24, 30, 23, 16, 13, 17, 26, 34, 30, 20, 10, 5]
COLUMNS = {
    "cuisine_types": "id cuisine_type",
    "dish_categories": "id category_name",
    "ingredients": "id name",
    "transport_types": "id transport_type",
    "districts": "id district_name difficulty_coefficient",
    "addresses": "id address district_id latitude longitude",
    "restaurants": "id restaurant_name cuisine_id address_id rating delivery_radius",
    "restaurant_schedule": "restaurant_id day_of_week opening_time closing_time",
    "dishes": "dish_id restaurant_id dish_name category_id price weight is_available",
    "dish_ingredients": "dish_id ingredient_id",
    "couriers": "id courier_name transport_type_id delivery_radius latitude longitude max_active_orders",
    "courier_shifts": "id courier_id started_at ended_at",
    "orders": "order_id restaurant_id address_id courier_id assigned_at",
    "order_dishes": "order_id dish_id quantity unit_price",
    "order_status_history": "order_id status_id changed_at",
    "courier_feedback": "order_id tips rating"
}


def three_months_before(moment):
    month = (moment.month - 4) % 12 + 1
    year = moment.year - int(moment.month <= 3)
    day = min(moment.day, calendar.monthrange(year, month)[1])
    return moment.replace(year=year, month=month, day=day)


def distance(a, b):
    dy = (a[0] - b[0]) * 111.2
    dx = (a[1] - b[1]) * 111.2 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(dx, dy)


def point(rng, lat, lon, radius):
    angle = rng.uniform(0, math.tau)
    r = radius * math.sqrt(rng.random())
    return round(lat + r * math.cos(angle) / 111.2, 6), round(lon + r * math.sin(angle) / 55.7, 6)


def make_catalog(data, rng):
    for table, names in [("cuisine_types", CUISINES), ("dish_categories", CATEGORIES),
                         ("transport_types", TRANSPORT)]:
        data[table].extend(enumerate(names, 1))

    for zone, (name, lat, lon, difficulty, streets) in enumerate(DISTRICTS, 1):
        data["districts"].append((zone, name, difficulty))
        for i in range(100):
            address_id = (zone - 1) * 100 + i + 1
            address = f"Санкт-Петербург, {streets.split('|')[i % 5]}, д. {i // 5 + 1}"
            coords = point(rng, lat, lon, 0.65 if i < 3 else 2.45)
            data["addresses"].append((address_id, address, zone, *coords))

    ingredients = {}
    schedules = defaultdict(list)
    for rid, name in enumerate(RESTAURANTS, 1):
        zone, slot = divmod(rid - 1, 3)
        cuisine = CUISINE_IDS[rid - 1]
        radius = rng.choice([4, 5, 6, 7])
        data["restaurants"].append((rid, name, cuisine, zone * 100 + slot + 1,
                                    rng.randint(392, 499) / 100, radius))
        for day in range(1, 8):
            if slot == 0:
                periods = [(0, 0)]
            elif slot == 1:
                periods = [(10, 2 if day in (5, 6) else 23)]
            elif day == 1:
                periods = []
            else:
                periods = [(10, 15), (16, 22)]
            for start, finish in periods:
                data["restaurant_schedule"].append((rid, day, f"{start:02}:00", f"{finish:02}:00"))
                for h in range(start, finish + (24 if finish <= start else 0)):
                    weekday = (day - 1 + h // 24) % 7
                    schedules[weekday, h % 24].append(rid)

        menu = MENUS[cuisine - 1].strip().splitlines() + EXTRAS.strip().splitlines()
        markup = rng.uniform(0.90, 1.22)
        unavailable = rng.choice([8, 9, 10, 11, 12, 16, 17, 18, 21, 22, 26, 27])
        for position, line in enumerate(menu, 1):
            did = len(data["dishes"]) + 1
            title, price, weight, parts = line.split("|")
            category = 1 + int(position > 12) + int(position > 18) + int(position > 22)
            price = round(int(price) * markup / 10) * 10
            data["dishes"].append((did, rid, title, category, price, int(weight), position != unavailable))
            for part in parts.split(","):
                iid = ingredients.setdefault(part, len(ingredients) + 1)
                data["dish_ingredients"].append((did, iid))

    data["ingredients"].extend((iid, name) for name, iid in ingredients.items())
    return schedules


def make_couriers(data, rng, start, end):
    names = rng.sample([f"{first} {last}" for first in FIRST for last in LAST], 100)
    by_zone = defaultdict(list)
    first_day = start.replace(hour=0, minute=0, second=0, microsecond=0) - DAY
    for cid, name in enumerate(names, 1):
        zone, slot = divmod(cid - 1, 10)
        lat, lon = DISTRICTS[zone][1:3]
        transport = [1, 2, 3, 2, 3, 1, 2, 3, 2, 3][slot]
        radius = [0, 2.5, 5, 9][transport]
        limit = [0, 2, 3, 3][transport]
        data["couriers"].append((cid, name, transport, radius, *point(rng, lat, lon, 1.8), limit))
        day = first_day
        while day <= end:
            shift = SHIFTS[(day.toordinal() + slot + zone) % 10]
            if shift:
                begin, finish = (day + h * HOUR for h in shift)
                if begin <= end and finish > start:
                    sid = len(data["courier_shifts"]) + 1
                    data["courier_shifts"].append((sid, cid, begin, finish if finish <= end else None))
                    for shift_day in range(begin.toordinal(), (finish - MINUTE).toordinal() + 1):
                        by_zone[zone, shift_day].append((cid, begin, finish))
            day += DAY
    return by_zone


def choose_items(rng, rid, menus):
    main, snack, dessert, drink = menus[rid]
    favorite = main[(rid - 1) % 4]
    first = favorite if rng.random() < 0.36 else rng.choice(main)
    items = {first: rng.choices([1, 2, 3], [82, 16, 2])[0]}
    if rng.random() < 0.46:
        second = rng.choice(main)
        items[second] = items.get(second, 0) + 1
    if rng.random() < 0.58:
        items[rng.choice(snack)] = 1
    if rng.random() < 0.32:
        items[rng.choice(dessert)] = 1
    if rng.random() < 0.75:
        beverage = drink[(rid - 1) % 3] if first == favorite and rng.random() < 0.85 else rng.choice(drink)
        items[beverage] = rng.choice([1, 1, 1, 2])
    return items

def order_times(rng, start, end, count):
    cutoff = end - 4 * HOUR
    hours, weights = [], []
    t = start.replace(minute=0, second=0, microsecond=0)
    while t < cutoff:
        left, right = max(t, start), min(t + HOUR, cutoff)
        seconds = int((right - left).total_seconds())
        if seconds > 0:
            hours.append((left, seconds))
            weights.append(seconds * DEMAND[t.hour] * (1.3 if t.weekday() >= 5 else 1))
        t += HOUR

    active = min(24, count // 10)
    times = []
    for left, seconds in rng.choices(hours, weights, k=count - active):
        times.append((left + timedelta(seconds=rng.randrange(seconds)), 5))
    for i in range(active):
        stage = (4, 3, 2, 1, 2, 1)[i % 6]
        age = {1: (1, 2), 2: (5, 14), 3: (36, 44), 4: (51, 61)}[stage]
        times.append((end - rng.randint(*age) * MINUTE - timedelta(seconds=i), stage))
    return sorted(times)


def make_orders(data, rng, start, end, count, schedules, shifts):
    menus = defaultdict(lambda: [[], [], [], []])
    prices = {}
    for did, rid, _, category, price, _, available in data["dishes"]:
        if available:
            menus[rid][category - 1].append(did)
            prices[did] = price

    couriers = {row[0]: row for row in data["couriers"]}
    speed = {cid: rng.uniform(0.82, 1.15) for cid in couriers}
    quality = {cid: (0.985 if cid % 5 == 0 else rng.uniform(0.58, 0.92)) for cid in couriers}
    preparation = {rid: rng.randint(16, 32) if rid % 5 else rng.randint(42, 49)
                   for rid, *_ in data["restaurants"]}
    popularity = [rng.uniform(0.6, 1.6) for _ in RESTAURANTS]
    customers = defaultdict(list)
    for rid, _, _, restaurant_address, _, radius in data["restaurants"]:
        origin = data["addresses"][restaurant_address - 1][3:]
        for aid, _, zone, lat, lon in data["addresses"]:
            if (aid - 1) % 100 < 3:
                continue
            km = distance(origin, (lat, lon))
            if km <= radius:
                customers[rid].append((aid, zone, km))

    busy = defaultdict(list)
    for accepted, stage in order_times(rng, start, end, count):
        opened = schedules[accepted.weekday(), accepted.hour]
        weights = [popularity[r - 1] for r in opened]
        peak = accepted.hour in (12, 13, 18, 19, 20)
        for attempt in range(400):
            rid = rng.choices(opened, weights)[0]
            aid, zone, km = rng.choice(customers[rid])
            items = choose_items(rng, rid, menus)
            cooking = accepted + rng.randint(1, 4) * MINUTE
            minutes = preparation[rid] + rng.randint(-7, 7) + 2 * len(items) + 6 * peak
            ready = cooking + minutes * MINUTE
            if stage == 3:
                ready = end - rng.randint(1, 5) * MINUTE
            if stage == 4:
                ready = end - rng.randint(12, 18) * MINUTE
            if stage <= 2 or (stage == 3 and attempt > 20):
                cid, assigned = None, None
                events = [accepted, cooking][:stage] if stage <= 2 else [accepted, cooking, ready]
                break

            assigned = max(accepted + MINUTE, ready - rng.randint(5, 18) * MINUTE)
            pickup = ready + rng.randint(2, 8) * MINUTE
            local = (rid - 1) // 3
            options = []
            for cid, shift_start, shift_end in shifts[local, assigned.toordinal()]:
                if not shift_start <= assigned < shift_end:
                    continue
                _, _, mode, radius, _, _, limit = couriers[cid]
                busy[cid] = [finish for finish in busy[cid] if finish > accepted]
                load = sum(finish > assigned for finish in busy[cid])
                if km > radius or load >= limit:
                    continue
                traffic = 1.0
                if pickup.hour in (8, 9, 17, 18, 19, 20):
                    traffic = [0, 1.05, 1.22, 1.52][mode]
                elif pickup.hour in (12, 13, 14):
                    traffic = 1.15
                difficulty = DISTRICTS[zone - 1][3]
                base = 14 + km * [0, 15, 8, 5][mode] + 4 * load
                travel = round(base * traffic * difficulty * speed[cid] * rng.uniform(0.85, 1.15))
                finish = pickup + min(travel, 145) * MINUTE
                if stage == 5 and (finish > shift_end or finish > end):
                    continue
                if stage < 5 and shift_end <= end:
                    continue
                options.append((cid, finish, 1 / (1 + load)))
            if not options:
                continue
            cid, finish, _ = rng.choices(options, [v[2] for v in options])[0]
            busy[cid].append(finish if stage == 5 else end + HOUR)
            events = [accepted, cooking, ready, pickup, finish][:stage]
            break
        else:
            raise RuntimeError(f"Не удалось назначить курьера на {accepted}. Уменьши число заказов.")

        oid = len(data["orders"]) + 1
        data["orders"].append((oid, rid, aid, cid, assigned))
        total = 0
        for did, quantity in items.items():
            price = prices[did]
            if accepted < end - 45 * DAY:
                price = round(price * 0.95 / 10) * 10
            total += price * quantity
            data["order_dishes"].append((oid, did, quantity, price))
        for status, moment in zip(STAGES, events):
            data["order_status_history"].append((oid, status, moment))

        if stage == 5 and rng.random() < 0.68:
            delay = (finish - pickup) / MINUTE
            prob = quality[cid] - min(0.24, max(0, delay - 55) * 0.003)
            rating = 5 if rng.random() < prob else rng.choices([4, 3, 2, 1], [82, 13, 4, 1])[0]
            tips = None
            if rng.random() < [0, 0.02, 0.05, 0.11, 0.32, 0.62][rating]:
                tips = max(10, round(total * rng.choice([0.03, 0.05, 0.07, 0.10]) / 10) * 10)
                if rng.random() < 0.08:
                    rating = None
            data["courier_feedback"].append((oid, tips, rating))


def sql_value(value):
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, datetime):
        value = value.isoformat(sep=" ", timespec="seconds")
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    return str(value)


def write_sql(path, data):
    with path.open("w", encoding="utf-8", newline="\n") as out:
        out.write("BEGIN;\nSET LOCAL search_path = food_delivery, pg_temp;\n")
        out.write("SET LOCAL standard_conforming_strings = on;\n\n")
        for table, names in COLUMNS.items():
            rows = data[table]
            columns = ", ".join(names.split())
            for i in range(0, len(rows), 1000):
                batch = rows[i:i + 1000]
                out.write(f"INSERT INTO {table} ({columns})\n")
                if table == "order_status_history":
                    out.write("SELECT v.oid, (SELECT id FROM statuses WHERE status = v.stage), "
                              "v.moment::timestamptz\nFROM (VALUES\n")
                else:
                    out.write("VALUES\n")
                out.write(",\n".join("(" + ", ".join(map(sql_value, row)) + ")" for row in batch))
                if table == "order_status_history":
                    out.write("\n) AS v(oid, stage, moment)")
                out.write(";\n\n")
            if rows and (names.startswith("id ") or table in ("orders", "dishes")):
                key = names.split()[0]
                next_id = max(row[0] for row in rows) + 1
                out.write(f"ALTER TABLE {table} ALTER COLUMN {key} RESTART WITH {next_id};\n\n")
        out.write("COMMIT;\n")


def parse_date(value):
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        result = result.replace(tzinfo=MSK)
    return result.astimezone(MSK).replace(microsecond=0)


def generate(seed, end, count):
    rng = random.Random(seed)
    data = {name: [] for name in COLUMNS}
    start = three_months_before(end)
    schedules = make_catalog(data, rng)
    shifts = make_couriers(data, rng, start, end)
    make_orders(data, rng, start, end, count, schedules, shifts)
    return data


def main():
    parser = argparse.ArgumentParser(description="Данные для схемы food_delivery в PostgreSQL")
    parser.add_argument("--seed", type=int, default=67695242, help="Начальное значение генератора")
    parser.add_argument("--orders", type=int, default=30000, help="Количество заказов")
    parser.add_argument("--as-of", type=parse_date, help="Конец периода, например 2026-12-12T18:00 по Москве")
    parser.add_argument("--output", type=Path, default=Path("data.sql"), help="Выходной SQL-файл")
    args = parser.parse_args()
    if args.orders < 1:
        parser.error("Количество заказов должно быть положительным")
    end = args.as_of or datetime.now(MSK).replace(microsecond=0)
    data = generate(args.seed, end, args.orders)
    write_sql(args.output, data)
    print(f"Период с {three_months_before(end)} по {end}, seed={args.seed}")
    for table, rows in data.items():
        print(f"{table:25} {len(rows):>7}")
    print(f"Файл {args.output.resolve()}")


if __name__ == "__main__":
    main()
