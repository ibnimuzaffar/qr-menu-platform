from sqlalchemy.orm import Session

from app.auth import hash_password
from app.models import DEFAULT_THEME_CONFIG_JSON, Cafe, Dish

RAHMATCHON_DISHES = [
    {
        "name": "Плов по-самаркандски",
        "category": "Горячие блюда",
        "price": 48,
        "description": "Рассыпчатый рис лазер с нежной говядиной, жёлтой морковью, нутом и зирой.",
        "image_url": "https://images.unsplash.com/photo-1512058564366-18510be2db19?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Шашлык из баранины",
        "category": "Горячие блюда",
        "price": 56,
        "description": "Сочные кусочки баранины на углях, подаются с маринованным луком и зеленью.",
        "image_url": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Манты с говядиной",
        "category": "Горячие блюда",
        "price": 38,
        "description": "Крупные паровые манты с рубленой говядиной, луком и соусом катык (5 шт.).",
        "image_url": "https://images.unsplash.com/photo-1534422298391-e4f8c172dddb?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Лагман домашний",
        "category": "Супы",
        "price": 36,
        "description": "Тянутая вручную лапша в насыщенном мясном бульоне с овощами и специями.",
        "image_url": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Шурпа из ягнёнка",
        "category": "Супы",
        "price": 34,
        "description": "Ароматный наваристый суп с картофелем, морковью, болгарским перцем и кинзой.",
        "image_url": "https://images.unsplash.com/photo-1547592166-23ac45744acd?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Салат Ачичук",
        "category": "Салаты",
        "price": 18,
        "description": "Тонко нарезанные спелые томаты, красный лук и свежий базилик.",
        "image_url": "https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Салат Цезарь с курицей",
        "category": "Салаты",
        "price": 32,
        "description": "Хрустящий романо, куриное филе гриль, пармезан, гренки и соус цезарь.",
        "image_url": "https://images.unsplash.com/photo-1550304943-4f24f54ddde9?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Самса с мясом",
        "category": "Выпечка",
        "price": 14,
        "description": "Слоёная выпечка из тандыра с сочной начинкой из рубленой говядины и лука.",
        "image_url": "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Лепёшка из тандыра",
        "category": "Выпечка",
        "price": 8,
        "description": "Тёплая хрустящая лепёшка с кунжутом прямо из тандыра.",
        "image_url": "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Чизкейк классический",
        "category": "Десерты",
        "price": 28,
        "description": "Нежный сливочный чизкейк на песочной основе с ягодным топпингом.",
        "image_url": "https://images.unsplash.com/photo-1533134242443-d4fd215305ad?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Шоколадный торт",
        "category": "Десерты",
        "price": 26,
        "description": "Влажный шоколадный бисквит с кремом из тёмного бельгийского шоколада.",
        "image_url": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Лимонад маракуйя-мята",
        "category": "Напитки",
        "price": 22,
        "description": "Освежающий домашний лимонад с пюре маракуйи, лаймом и свежей мятой (400 мл).",
        "image_url": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
]


AROMA_DISHES = [
    {
        "name": "Капучино",
        "category": "Кофе",
        "price": 24,
        "description": "Классический эспрессо с бархатистой молочной пенкой (300 мл).",
        "image_url": "https://images.unsplash.com/photo-1572442388796-11668a67e53d?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Латте карамель",
        "category": "Кофе",
        "price": 28,
        "description": "Нежный кофейно-молочный напиток с солёной карамелью (350 мл).",
        "image_url": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Айс Американо",
        "category": "Кофе",
        "price": 20,
        "description": "Двойной эспрессо со льдом и холодной фильтрованной водой (350 мл).",
        "image_url": "https://images.unsplash.com/photo-1517701550927-30cf4ba1dba5?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Круассан сливочный",
        "category": "Выпечка",
        "price": 18,
        "description": "Хрустящий французский круассан на натуральном сливочном масле.",
        "image_url": "https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
    {
        "name": "Чизкейк Сан-Себастьян",
        "category": "Десерты",
        "price": 32,
        "description": "Карамелизированный баскский чизкейк с нежной кремовой серединкой.",
        "image_url": "https://images.unsplash.com/photo-1533134242443-d4fd215305ad?auto=format&fit=crop&w=800&q=80",
        "is_available": True,
    },
]


def seed_initial_data(db: Session) -> int:
    """Заполняет базу начальными кафе и блюдами, если таблица cafes пустая."""
    if db.query(Cafe).first() is not None:
        return 0

    rahmatchon = Cafe(
        name="Кафе «Рахматчон»",
        slug="rahmatchon",
        admin_login="rahmatchon",
        admin_password_hash=hash_password("12345"),
        theme_config=DEFAULT_THEME_CONFIG_JSON,
    )
    aroma = Cafe(
        name="Кофейня «Арома»",
        slug="aroma",
        admin_login="aroma",
        admin_password_hash=hash_password("12345"),
        theme_config=DEFAULT_THEME_CONFIG_JSON,
    )
    db.add_all([rahmatchon, aroma])
    db.flush()

    dishes = [
        *[Dish(cafe_id=rahmatchon.id, **item) for item in RAHMATCHON_DISHES],
        *[Dish(cafe_id=aroma.id, **item) for item in AROMA_DISHES],
    ]
    db.add_all(dishes)
    db.commit()
    return len(dishes)
