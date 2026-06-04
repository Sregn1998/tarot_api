from sqlalchemy import Column, String, Text, DateTime, Integer, Boolean, Float, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from datetime import datetime
from typing import Optional, List
import uuid


class Base(DeclarativeBase):
    pass


class TarotCard(Base):
    __tablename__ = "tarot_cards"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    name_ru: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    arcana_type: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    suit: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    meaning_upright: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    meaning_reversed: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name_en": self.name_en,
            "name_ru": self.name_ru,
            "arcana_type": self.arcana_type,
            "meaning_upright": self.meaning_upright,
            "meaning_reversed": self.meaning_reversed
        }


class User(Base):
    __tablename__ = "users"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    telegram_id: Mapped[Optional[int]] = mapped_column(Integer, unique=True, nullable=True)
    web_email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, nullable=True)
    subscription_end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    free_readings_left: Mapped[int] = mapped_column(Integer, default=3)
    
    @property
    def has_active_subscription(self) -> bool:
        """Проверяет, активна ли подписка у пользователя"""
        if self.subscription_end_date is None:
            return False
        return self.subscription_end_date > datetime.utcnow()
    
    readings: Mapped[List["Reading"]] = relationship("Reading", back_populates="user", lazy="selectin")


class Reading(Base):
    __tablename__ = "readings"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    spread_type = Column(String(50))  # 'one_card', 'three_cards', 'celtic_cross'
    question = Column(Text, nullable=True)
    ai_response = Column(Text, nullable=True)
    
    user: Mapped["User"] = relationship("User", back_populates="readings")
    cards: Mapped[List["ReadingCard"]] = relationship("ReadingCard", back_populates="reading", lazy="selectin")


class ReadingCard(Base):
    __tablename__ = "reading_cards"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    reading_id: Mapped[str] = mapped_column(String(36), ForeignKey("readings.id"))
    card_id: Mapped[int] = mapped_column(Integer, ForeignKey("tarot_cards.id"))
    position: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    position_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_reversed: Mapped[bool] = mapped_column(Boolean, default=False)
    
    reading: Mapped["Reading"] = relationship("Reading", back_populates="cards")
    card: Mapped["TarotCard"] = relationship("TarotCard")


class Payment(Base):
    __tablename__ = "payments"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))
    platform: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    amount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="RUB")
    transaction_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    status: Mapped[str] = mapped_column(String(20), default="pending")