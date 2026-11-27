// Пока бэкенда нет — здесь будет заглушка.
// Когда развернём FastAPI на Render, заменим URL на реальный.

const API_URL = 'https://your-backend.onrender.com/api/contact'; // ← заменим позже

const form = document.getElementById('contact-form');
const statusEl = document.getElementById('form-status');

form.addEventListener('submit', async (e) => {
  e.preventDefault();

  const data = {
    name: form.name.value.trim(),
    contact: form.contact.value.trim(),
    message: form.message.value.trim(),
  };

  // Простая валидация
  if (!data.name || !data.contact || !data.message) {
    showStatus('Заполните все поля.', 'error');
    return;
  }

  const btn = form.querySelector('button');
  btn.disabled = true;
  btn.textContent = 'Отправка...';
  showStatus('', '');

  try {
    const res = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    if (!res.ok) throw new Error('Ошибка сервера');

    showStatus('Сообщение отправлено! Отвечу в ближайшее время. ✅', 'success');
    form.reset();
  } catch (err) {
    showStatus('Не удалось отправить. Попробуйте позже или напишите напрямую в Telegram.', 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Отправить';
  }
});

function showStatus(text, type) {
  statusEl.textContent = text;
  statusEl.className = 'form-status' + (type ? ' ' + type : '');
}