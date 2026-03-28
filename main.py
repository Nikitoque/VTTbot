"""
Главный файл Telegram бота для распознавания речи.
Запуск: python main.py
"""

import logging

from telegram.request import HTTPXRequest
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters

from bot.handlers import start_handler, voice_handler, init_stt_model

# === КОНФИГУРАЦИЯ ===

# Токен бота от @BotFather
TOKEN = "8645516104:AAHPEaUnJlrnJoGJQ6zcq9PoPxByNg5_Y3s"

# Размер модели Whisper: "tiny" (быстрая), "base" (баланс), "small" (качество)
MODEL_SIZE = "small"

# === ПРОКСИ ===
# Telegram API заблокирован в некоторых странах (Россия, Китай и др.)
# Если бот не может подключиться к api.telegram.org — нужен прокси.

# Варианты:
# 1. SOCKS5 (например, Shadowsocks, V2Ray):
#    "socks5://127.0.0.1:10808"
#    "socks5://user:pass@host:port" (с авторизацией)
#
# 2. HTTP/HTTPS прокси:
#    "http://127.0.0.1:7890"
#    "https://user:pass@host:port" (с авторизацией)
#
# 3. None — без прокси (если Telegram доступен напрямую)
USE_PROXY = False  # Поставь False, если прокси не нужен
PROXY_URL = "socks5://127.0.0.1:10808"


# === НАСТРОЙКА ЛОГИРОВАНИЯ ===

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)


# === ЗАПУСК БОТА ===

if __name__ == "__main__":
    # 1. Загружаем модель распознавания речи
    init_stt_model(model_size=MODEL_SIZE)

    # 2. Настраиваем HTTP-клиент
    #    Если USE_PROXY = True — все запросы к Telegram API пойдут через прокси
    #    Если USE_PROXY = False — прямое подключение
    if USE_PROXY:
        request = HTTPXRequest(proxy_url=PROXY_URL)
        print(f"Используется прокси: {PROXY_URL}")
    else:
        request = HTTPXRequest()

    # 3. Создаём бота с настроенным HTTP-клиентом
    app = ApplicationBuilder().token(TOKEN).request(request).build()

    # 4. Регистрируем обработчики
    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(MessageHandler(filters.VOICE, voice_handler))

    # 5. Запускаем polling
    print("Бот запущен...")
    app.run_polling()
