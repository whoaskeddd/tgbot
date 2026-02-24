# Weather Telegram Bot

Telegram бот для ежедневных уведомлений о погоде.

## Функции

- Установка города пользователя
- Автоматическая рассылка погоды утром и вечером
- Получение текущей погоды по команде

## Установка

### 1. Клонирование репозитория

```bash
cd tgbot-recovered
```

### 2. Создание виртуального окружения

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate  # Windows
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Создание .env файла

Создайте файл `.env` в корневой директории:

```
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
OPENWEATHERMAP_API_KEY=your_openweathermap_api_key
MORNING_HOUR=7
EVENING_HOUR=18
```

- `TELEGRAM_BOT_TOKEN` - токен бота от [@BotFather](https://t.me/BotFather)
- `OPENWEATHERMAP_API_KEY` - API ключ с [OpenWeatherMap](https://openweathermap.org/api)
- `MORNING_HOUR` - час утренней рассылки (по умолчанию 7)
- `EVENING_HOUR` - час вечерней рассылки (по умолчанию 18)

## Запуск

```bash
source venv/bin/activate
python main.py
```

## Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Приветственное сообщение |
| `/setcity` | Установить город |
| `/mycity` | Показать текущий город |
| `/weather` | Получить текущую погоду |
| `/delete` | Удалить подписку |

## Структура базы данных

SQLite база данных (`weather_bot.db`) создается автоматически при первом запуске.

Таблица `users`:
- `user_id` - ID пользователя Telegram (PRIMARY KEY)
- `username` - имя пользователя
- `city` - название города
- `timezone` - часовой пояс (по умолчанию UTC)
