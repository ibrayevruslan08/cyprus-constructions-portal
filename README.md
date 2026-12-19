# Cyprus Constructions · портал агента

Статический сайт (GitHub Pages): витрина для агентов, подбор юнитов Aloha Beach Resort, Phuket Health & Wellness Resort, Bahamas Homes, Hawaii Homes, Edremit Villas и перепродажи (Mykonos, IDYLL, Pearl Island), калькулятор рассрочки и КП в PDF (с логотипом Cyprus Constructions или под брендом агентства), отправка в WhatsApp.

- `data.js` собирается скриптом `build/build_data.py` из `build/data.tpl.js` (тексты) и `build/units.json` (юниты из прайс-листов застройщика).
- `app.js` — интерфейс, `pdf.js` — КП на canvas, `style.css` — стили.
- `backend/` — сервер на Google Таблице и Apps Script (аккаунты агентов, КП, статусы юнитов, админка). Инструкция: `backend/SETUP.md`.
- `tests/` — проверки на Playwright с локальной копией сервера (`tests/mock/server.js`).
