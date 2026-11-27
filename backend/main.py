import os
import html
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, EmailStr
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

if not BOT_TOKEN or not CHAT_ID:
    raise RuntimeError("BOT_TOKEN и CHAT_ID должны быть заданы в .env")

app = FastAPI(title="Portfolio Contact API")

# CORS: разрешаем запросы с GitHub Pages и локально
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://username.github.io",   # ← замените на ваш домен GitHub Pages
        "http://localhost:5500",        # Live Server в VS Code
        "http://127.0.0.1:5500",
    ],
    allow_methods=["POST"],
    allow_headers=["*"],
)

# Модель запроса
class ContactForm(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    contact: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1, max_length=2000)

@app.post("/api/contact")
async def contact(form: ContactForm):
    # Экранируем HTML, чтобы пользователь не мог внедрить разметку
    text = (
        "📩 <b>Новое сообщение с сайта</b>\n\n"
        f"<b>Имя:</b> {html.escape(form.name)}\n"
        f"<b>Контакт:</b> {html.escape(form.contact)}\n\n"
        f"<b>Сообщение:</b>\n{html.escape(form.message)}"
    )

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        # Логируем тело ответа Telegram — там обычно понятная причина
        print("Telegram error:", e.response.text)
        raise HTTPException(status_code=502, detail="Ошибка при отправке в Telegram")
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Telegram недоступен")

    return {"ok": True, "message": "Сообщение отправлено"}

@app.get("/")
async def root():
    return {"status": "ok"}