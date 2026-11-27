import os
import html
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Загружаем переменные окружения (локально из .env, на Render из настроек)
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

if not BOT_TOKEN or not CHAT_ID:
    raise RuntimeError("BOT_TOKEN и CHAT_ID должны быть заданы в .env или переменных окружения")

app = FastAPI(title="Portfolio Contact API")

# CORS: разрешаем запросы с GitHub Pages и локально
# ВАЖНО: замените username на ваш реальный никнейм GitHub!
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://zxcsadlight.github.io",  # Ваш GitHub Pages (судя по ссылке из скриншота)
        "http://localhost:5500",          # Live Server в VS Code
        "http://127.0.0.1:5500",
        "http://localhost:3000",          # На всякий случай
        "*"                               # Убираем эту строку, когда всё заработает (для безопасности)
    ],
    allow_methods=["POST", "GET", "OPTIONS"],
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
        # Таймаут увеличен до 15 секунд на случай медленного соединения
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        print("Telegram error:", e.response.text)  # Логи для отладки
        raise HTTPException(status_code=502, detail="Ошибка при отправке в Telegram")
    except httpx.RequestError as e:
        print("Telegram network error:", str(e))   # Логи для отладки
        raise HTTPException(status_code=503, detail="Telegram недоступен")

    return {"ok": True, "message": "Сообщение отправлено"}

@app.get("/")
async def root():
    return {"status": "ok", "message": "Backend is running!"}

# Блок для локального запуска (на Render он игнорируется, так как там используется команда uvicorn)
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
