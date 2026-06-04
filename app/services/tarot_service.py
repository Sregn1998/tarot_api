import random
from sqlalchemy.orm import Session
from app.models import User, TarotCard, Reading, ReadingCard
from typing import Dict, Any, List, Optional

class TarotService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_random_card(self) -> TarotCard:
        total_cards = self.db.query(TarotCard).count()
        if total_cards == 0:
            raise ValueError("No cards found in database. Please run import_cards.py first.")
        offset = random.randint(0, total_cards - 1)
        card = self.db.query(TarotCard).offset(offset).first()
        if card is None:
            raise ValueError("Failed to retrieve random card")
        return card
    
    def get_multiple_cards(self, count: int) -> List[TarotCard]:
        """Получить несколько случайных карт (без повторений)"""
        total_cards = self.db.query(TarotCard).count()
        if total_cards < count:
            raise ValueError(f"Not enough cards in database. Need {count}, have {total_cards}")
        
        all_ids = [c.id for c in self.db.query(TarotCard.id).all()]
        selected_ids = random.sample(all_ids, min(count, len(all_ids)))
        return self.db.query(TarotCard).filter(TarotCard.id.in_(selected_ids)).all()
    
    async def create_one_card_reading(self, user_id: str, question: str, ai_service=None) -> Dict[str, Any]:
        """Расклад на 1 карту"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")
        
        has_subscription = user.has_active_subscription
        free_left = user.free_readings_left
        
        if not has_subscription and free_left <= 0:
            raise ValueError("No readings left. Need subscription.")
        
        card = self.get_random_card()
        is_reversed = random.random() > 0.7
        
        # Получаем ID карты (для SQLAlchemy нужно целое число)
        card_id = card.id
        
        card_data = {
            "id": card_id,
            "name_en": card.name_en,
            "name_ru": card.name_ru or card.name_en,
            "meaning_upright": card.meaning_upright or "",
            "meaning_reversed": card.meaning_reversed or ""
        }
        
        # Формируем толкование
        meaning_text = card_data['meaning_reversed' if is_reversed else 'meaning_upright']
        interpretation = f"🎴 **{card.name_ru}** ({card.name_en})\n\n"
        interpretation += f"**Положение:** {'Перевёрнутое' if is_reversed else 'Прямое'}\n\n"
        interpretation += f"**Значение:** {meaning_text}\n\n"
        interpretation += f"**Совет:** Интерпретируйте эту карту в контексте вашего вопроса: «{question}»"
        
        # Сохраняем
        reading = Reading(
            user_id=user_id,
            spread_type="one_card",
            question=question,
            ai_response=interpretation
        )
        self.db.add(reading)
        self.db.flush()
        
        reading_card = ReadingCard(
            reading_id=reading.id,
            card_id=card_id,
            position=1,
            position_name="Совет",
            is_reversed=is_reversed
        )
        self.db.add(reading_card)
        
        if not has_subscription:
            user.free_readings_left = user.free_readings_left - 1
        
        self.db.commit()
        
        return {
            "reading_id": reading.id,
            "spread_type": "one_card",
            "cards": [{
                "position": 1,
                "position_name": "Совет",
                "card": card_data,
                "is_reversed": is_reversed
            }],
            "interpretation": interpretation,
            "readings_left": user.free_readings_left
        }
    
    async def create_three_cards_reading(
        self, 
        user_id: str, 
        question: str, 
        positions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Расклад на 3 карты
        positions: ['Прошлое', 'Настоящее', 'Будущее'] по умолчанию
        """
        # Задаём значения по умолчанию, если positions = None
        if positions is None:
            positions = ["Прошлое", "Настоящее", "Будущее"]
        
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")
        
        has_subscription = user.has_active_subscription
        free_left = user.free_readings_left
        
        if not has_subscription and free_left <= 0:
            raise ValueError("No readings left. Need subscription.")
        
        # Получаем 3 разные карты
        cards = self.get_multiple_cards(3)
        cards_data = []
        
        for i, card in enumerate(cards):
            is_reversed = random.random() > 0.7
            card_data = {
                "id": card.id,
                "name_en": card.name_en,
                "name_ru": card.name_ru or card.name_en,
                "meaning_upright": card.meaning_upright or "",
                "meaning_reversed": card.meaning_reversed or ""
            }
            cards_data.append({
                "position": i + 1,
                "position_name": positions[i],
                "card": card_data,
                "is_reversed": is_reversed
            })
        
        # Формируем толкование
        interpretation = f"**🔮 Расклад на 3 карты**\n\n"
        interpretation += f"**Вопрос:** {question}\n\n"
        
        for card_info in cards_data:
            meaning = card_info["card"]['meaning_reversed' if card_info["is_reversed"] else 'meaning_upright']
            interpretation += f"**{card_info['position_name']}** — {card_info['card']['name_ru']} ({'перевёрнутая' if card_info['is_reversed'] else 'прямая'})\n"
            interpretation += f"└ {meaning[:150]}...\n\n"
        
        interpretation += f"\n✨ **Общий совет:** Рассмотрите связь между этими тремя аспектами вашей ситуации."
        
        # Сохраняем
        reading = Reading(
            user_id=user_id,
            spread_type="three_cards",
            question=question,
            ai_response=interpretation
        )
        self.db.add(reading)
        self.db.flush()
        
        for card_info in cards_data:
            reading_card = ReadingCard(
                reading_id=reading.id,
                card_id=card_info["card"]["id"],
                position=card_info["position"],
                position_name=card_info["position_name"],
                is_reversed=card_info["is_reversed"]
            )
            self.db.add(reading_card)
        
        if not has_subscription:
            user.free_readings_left = user.free_readings_left - 1
        
        self.db.commit()
        
        return {
            "reading_id": reading.id,
            "spread_type": "three_cards",
            "cards": cards_data,
            "interpretation": interpretation,
            "readings_left": user.free_readings_left
        }