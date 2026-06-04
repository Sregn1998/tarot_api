import os
from openai import AsyncOpenAI
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

class AIService:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        self.client = AsyncOpenAI(api_key=api_key)
    
    async def get_reading(self, card_data: dict, user_question: str, is_reversed: bool) -> str:
        meaning = card_data.get("meaning_reversed") if is_reversed else card_data.get("meaning_upright")
        
        # Добавим fallback на случай пустых значений
        if not meaning:
            meaning = "Традиционное значение карты требует индивидуального толкования."
        
        prompt = f"""
        You are a wise and compassionate tarot reader.
        
        The user asked in Russian: "{user_question}"
        
        The card drawn is: {card_data.get("name_en", "Unknown")} ({card_data.get("name_ru", "Неизвестная карта")})
        This card is {"reversed" if is_reversed else "upright"}.
        Traditional meaning: {meaning}
        
        Please provide a personalized tarot reading in Russian (2-3 paragraphs).
        Interpret the card in the context of the user's question.
        Be insightful, specific, and helpful. Use warm, human language.
        """
        
        response = await self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8,
            max_tokens=500
        )
        
        # Исправление: явно извлекаем строку и обрабатываем случай None
        result = response.choices[0].message.content
        if result is None:
            # Fallback, если API вернул None
            return "К сожалению, не удалось сгенерировать толкование. Пожалуйста, попробуйте ещё раз."
        
        return result