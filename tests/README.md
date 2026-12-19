# Проверки портала

Нужны Node и Playwright (Chromium).

```bash
python3 -m http.server 8765            # из корня сайта
node tests/mock/server.js backend/Code.gs 8790   # Code.gs в Node, таблица в памяти
node tests/agent-flow.js               # агент без сервера: регистрация, фильтры, все карточки, КП, PDF, WhatsApp, мобильные ширины
node tests/server-flow.js              # с сервером: вход с двух устройств, дубли, админка, «продано», сброс пароля, блокировка
```

Каждая строка выводит `OK` или `FAIL`. В `server-flow.js` пароль админа — значение по умолчанию из `backend/Code.gs`.
