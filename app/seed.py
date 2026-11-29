from sqlalchemy.orm import Session

from app.models import Dish

SEED_DISHES = [
    {
        "name": "Плов по-самаркандски",
        "category": "Горячие блюда",
        "price": 48000,
        "description": "Рассыпчатый рис лазер с нежной говядиной, жёлтой морковью, нутом и зирой.",
        "image_url": "https://images.unsplash.com/photo-1512058564366-18510be2db19?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Шашлык из баранины",
        "category": "Горячие блюда",
        "price": 56000,
        "description": "Сочные кусочки баранины на углях, подаются с маринованным луком и зеленью.",
        "image_url": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Манты с говядиной",
        "category": "Горячие блюда",
        "price": 38000,
        "description": "Крупные паровые манты с рубленой говядиной, луком и соусом катык (5 шт.).",
        "image_url": "https://images.unsplash.com/photo-1534422298391-e4f8c172dddb?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Лагман домашний",
        "category": "Супы",
        "price": 36000,
        "description": "Тянутая вручную лапша в насыщенном мясном бульоне с овощами и специями.",
        "image_url": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Шурпа из ягнёнка",
        "category": "Супы",
        "price": 34000,
        "description": "Ароматный наваристый суп с картофелем, морковью, болгарским перцем и кинзой.",
        "image_url": "https://images.unsplash.com/photo-1547592166-23ac45744acd?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Салат Ачичук",
        "category": "Салаты",
        "price": 18000,
        "description": "Тонко нарезанные спелые томаты, красный лук и свежий базилик.",
        "image_url": "https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Салат Цезарь с курицей",
        "category": "Салаты",
        "price": 32000,
        "description": "Хрустящий романо, куриное филе гриль, пармезан, гренки и соус цезарь.",
        "image_url": "https://images.unsplash.com/photo-1550304943-4f24f54ddde9?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Самса с мясом",
        "category": "Выпечка",
        "price": 14000,
        "description": "Слоёная выпечка из тандыра с сочной начинкой из рубленой говядины и лука.",
        "image_url": "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Лепёшка из тандыра",
        "category": "Выпечка",
        "price": 8000,
        "description": "Тёплая хрустящая лепёшка с кунжутом прямо из тандыра.",
        "image_url": "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Чизкейк классический",
        "category": "Десерты",
        "price": 28000,
        "description": "Нежный сливочный чизкейк на песочной основе с ягодным топпингом.",
        "image_url": "https://images.unsplash.com/photo-1533134242443-d4fd215305ad?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Шоколадный торт",
        "category": "Десерты",
        "price": 26000,
        "description": "Влажный шоколадный бисквит с кремом из тёмного бельгийского шоколада.",
        "image_url": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Лимонад маракуйя-мята",
        "category": "Напитки",
        "price": 22000,
        "description": "Освежающий домашний лимонад с пюре маракуйи, лаймом и свежей мятой (400 мл).",
        "image_url": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
]


def seed_dishes(db: Session) -> int:
    """Заполняет таблицу dishes начальными блюдами, если она пустая."""
    if db.query(Dish).first() is not None:
        return 0

    dishes = [Dish(**item) for item in SEED_DISHES]
    db.add_all(dishes)
    db.commit()
    return len(dishes)
