from sqlalchemy.orm import Session
from app.models import User
from typing import Optional

class UserService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_or_create_telegram_user(self, telegram_id: Optional[int]) -> User:
        # Для тестирования или анонимных пользователей
        if telegram_id is None or telegram_id == 0:
            # Генерируем временный ID для анонимных пользователей
            import uuid
            anonymous_id = str(uuid.uuid4())
            # Проверяем, есть ли уже пользователь с таким анонимным ID
            user = self.db.query(User).filter(User.telegram_id == -1).first()
            if user:
                return user
            telegram_id = -1  # специальный ID для анонимов
        
        user = self.db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            user = User(telegram_id=telegram_id, free_readings_left=3)
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
        return user
    
    def activate_subscription(self, user_id: str, days: int = 30):
        from datetime import datetime, timedelta
        user = self.db.query(User).filter(User.id == user_id).first()
        if user:
            new_end = max(datetime.utcnow(), user.subscription_end_date or datetime.utcnow()) + timedelta(days=days)
            user.subscription_end_date = new_end
            self.db.commit()