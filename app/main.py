from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
import os

from app.database import get_db
from app.services.tarot_service import TarotService
from app.services.user_service import UserService
from app.models import TarotCard

app = FastAPI(title="Tarot API")

# Добавляем поддержку статических файлов
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web")
if os.path.exists(static_dir):
    app.mount("/web", StaticFiles(directory=static_dir), name="web")

class ReadingRequest(BaseModel):
    telegram_id: Optional[int] = None
    question: Optional[str] = "Общий расклад"

class ThreeCardsRequest(BaseModel):
    telegram_id: Optional[int] = None
    question: Optional[str] = "Общий расклад"
    positions: Optional[List[str]] = None  # None означает использовать стандартные

class ReadingResponse(BaseModel):
    reading_id: str
    spread_type: str
    cards: List[dict]
    interpretation: str
    readings_left: int

@app.post("/api/reading/one-card", response_model=ReadingResponse)
async def one_card_reading(
    request: ReadingRequest,
    db: Session = Depends(get_db)
):
    user_service = UserService(db)
    tarot_service = TarotService(db)
    
    try:
        user = user_service.get_or_create_telegram_user(request.telegram_id)
        
        result = await tarot_service.create_one_card_reading(
            user_id=user.id,
            question=request.question or "Общий расклад"
        )
        
        return ReadingResponse(
            reading_id=result["reading_id"],
            spread_type=result["spread_type"],
            cards=result["cards"],
            interpretation=result["interpretation"],
            readings_left=result["readings_left"]
        )
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@app.post("/api/reading/three-cards", response_model=ReadingResponse)
async def three_cards_reading(
    request: ThreeCardsRequest,
    db: Session = Depends(get_db)
):
    user_service = UserService(db)
    tarot_service = TarotService(db)
    
    try:
        user = user_service.get_or_create_telegram_user(request.telegram_id)
        
        result = await tarot_service.create_three_cards_reading(
            user_id=user.id,
            question=request.question or "Общий расклад",
            positions=request.positions  # Может быть None, сервис сам подставит значения
        )
        
        return ReadingResponse(
            reading_id=result["reading_id"],
            spread_type=result["spread_type"],
            cards=result["cards"],
            interpretation=result["interpretation"],
            readings_left=result["readings_left"]
        )
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@app.get("/api/cards")
async def get_all_cards(db: Session = Depends(get_db)):
    cards = db.query(TarotCard).all()
    return [c.to_dict() for c in cards]

@app.get("/test")
async def test_page():
    """Тестовая HTML страница"""
    test_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web", "index.html")
    if os.path.exists(test_file):
        return FileResponse(test_file)
    return {"error": "Test page not found. Create web/index.html"}

@app.get("/")
async def root():
    return {"message": "Tarot API is running! Available: /api/reading/one-card, /api/reading/three-cards, /test"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)