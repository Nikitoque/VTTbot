"""
Обработчики сообщений Telegram бота.
Содержит логику обработки команд и голосовых сообщений.
"""

import logging
import traceback

from telegram import Update
from telegram.ext import ContextTypes

from bot.audio import download_voice, convert_ogg_to_wav, cleanup_files
from stt.whisper_model import SpeechToText

# Настройка логирования для отслеживания работы бота
logger = logging.getLogger(__name__)


# Глобальный экземпляр модели распознавания речи
# Инициализируется один раз при старте бота для экономии памяти
stt_model: SpeechToText = None


def init_stt_model(model_size: str = "base") -> None:
    """
    Инициализировать модель распознавания речи.
    Вызывается один раз при запуске бота.

    Args:
        model_size: Размер модели Whisper ("tiny", "base", "small")
    """
    global stt_model
    logger.info(f"Загрузка модели Whisper ({model_size})...")
    stt_model = SpeechToText(model_size=model_size)
    logger.info("Модель загружена успешно")


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик команды /start.
    Приветствует пользователя и объясняет функционал бота.
    """
    await update.message.reply_text(
        "Привет! Я бот для распознавания речи.\n\n"
        "Отправь мне голосовое сообщение, и я преобразую его в текст.\n\n"
        "Поддерживаемые языки: русский, английский и другие."
    )


async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик голосовых сообщений.
    Скачивает аудио, конвертирует в WAV, распознаёт речь и отправляет текст.

    Поток обработки:
    1. Скачивание голосового сообщения (OGG)
    2. Конвертация OGG → WAV
    3. Распознавание речи через Whisper
    4. Отправка текста пользователю
    5. Удаление временных файлов
    """
    ogg_path = None
    wav_path = None

    try:
        # Уведомляем пользователя о начале обработки
        processing_msg = await update.message.reply_text("Обрабатываю голосовое сообщение...")

        # Шаг 1: Скачиваем голосовое сообщение
        voice = update.message.voice
        ogg_path = await download_voice(voice, context.bot)
        logger.info(f"Голосовое сообщение скачано: {ogg_path}")

        # Шаг 2: Конвертируем OGG в WAV (формат, понятный Whisper)
        wav_path = convert_ogg_to_wav(ogg_path)
        logger.info(f"Аудио сконвертировано в WAV: {wav_path}")

        # Шаг 3: Распознаём речь
        text = stt_model.transcribe(wav_path, language="ru")
        logger.info(f"Распознанный текст: {text}")

        # Шаг 4: Отправляем результат пользователю
        if text:
            # Если текст распознан — отправляем его
            await processing_msg.edit_text(f"{text}")
        else:
            # Если текст пустой — значит речь не была распознана
            await processing_msg.edit_text(
                "Не удалось распознать речь. Попробуйте записать сообщение громче."
            )

    except Exception as e:
        # Логируем ошибку с полным traceback для отладки
        logger.error(f"Ошибка при обработке голосового сообщения: {e}")
        logger.error(traceback.format_exc())
        print(f"ОШИБКА: {e}")
        print(traceback.format_exc())
        await update.message.reply_text(
            "Произошла ошибка при обработке сообщения. Попробуйте ещё раз."
        )

    finally:
        # Шаг 5: Удаляем временные файлы в любом случае (даже при ошибке)
        cleanup_files(ogg_path, wav_path)
