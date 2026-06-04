#!/usr/bin/env python3
import sys
import requests
from app.database import SessionLocal, engine
from app.models import Base, TarotCard

def import_cards():
    print("🚀 Starting card import...")
    
    # Создаём таблицы
    Base.metadata.create_all(engine)
    print("✓ Database tables created")
    
    db = SessionLocal()
    
    # Проверяем, есть ли уже карты
    existing_cards = db.query(TarotCard).count()
    if existing_cards > 0:
        print(f"⚠️ Database already has {existing_cards} cards. Skipping import.")
        db.close()
        return
    
    # Загружаем данные
    url = "https://dajeki.github.io/tarot-api/all.json"
    print(f"📥 Fetching data from {url}...")
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        print(f"✓ Data fetched successfully")
    except Exception as e:
        print(f"❌ Failed to fetch data: {e}")
        db.close()
        sys.exit(1)
    
    russian_names = {
        "The Fool": "Шут",
        "The Magician": "Маг",
        "The High Priestess": "Верховная Жрица",
        "The Empress": "Императрица",
        "The Emperor": "Император",
        "The Hierophant": "Верховный Жрец",
        "The Lovers": "Влюблённые",
        "The Chariot": "Колесница",
        "Strength": "Сила",
        "The Hermit": "Отшельник",
        "Wheel of Fortune": "Колесо Фортуны",
        "Justice": "Справедливость",
        "The Hanged Man": "Повешенный",
        "Death": "Смерть",
        "Temperance": "Умеренность",
        "The Devil": "Дьявол",
        "The Tower": "Башня",
        "The Star": "Звезда",
        "The Moon": "Луна",
        "The Sun": "Солнце",
        "Judgement": "Суд",
        "The World": "Мир"
    }
    
    def get_suit_by_id(card_id: int) -> str | None:
        if card_id <= 21:
            return None
        if card_id <= 35:
            return "wands"
        if card_id <= 49:
            return "cups"
        if card_id <= 63:
            return "swords"
        return "pentacles"
    
    cards_added = 0
    
    for card_name, card_data in data["card"].items():
        card_id = card_data["id"]
        
        if card_id <= 21:
            arcana_type = "major"
            suit = None
        else:
            arcana_type = "minor"
            suit = get_suit_by_id(card_id)
        
        card = TarotCard(
            name_en=card_name,
            name_ru=russian_names.get(card_name, card_name),
            arcana_type=arcana_type,
            suit=suit,
            number=card_id,
            meaning_upright=card_data.get("upright", ""),
            meaning_reversed=card_data.get("reversed", "")
        )
        db.add(card)
        cards_added += 1
    
    db.commit()
    db.close()
    print(f"✅ Successfully imported {cards_added} cards!")

if __name__ == "__main__":
    import_cards()