"""
Модуль для загрузки и конвертации аудиофайлов.
Telegram отправляет голосовые сообщения в формате OGG (Opus),
а Whisper требует WAV, поэтому нужна конвертация.

Используем ffmpeg напрямую через subprocess — это надёжнее pydub.
"""

import os
import subprocess
import tempfile


async def download_voice(voice, bot) -> str:
    """
    Скачать голосовое сообщение из Telegram и сохранить как OGG файл.

    Args:
        voice: Объект Voice из Telegram (update.message.voice)
        bot: Экземпляр бота для загрузки файла

    Returns:
        Путь к сохранённому OGG файлу
    """
    # Получаем объект файла по file_id
    file = await bot.get_file(voice.file_id)

    # Создаём временный файл с расширением .ogg
    temp_ogg = tempfile.NamedTemporaryFile(suffix=".ogg", delete=False)
    temp_ogg_path = temp_ogg.name
    temp_ogg.close()

    # Скачиваем файл с серверов Telegram
    await file.download_to_drive(temp_ogg_path)

    return temp_ogg_path


def convert_ogg_to_wav(ogg_path: str) -> str:
    """
    Конвертировать OGG файл в WAV формат для Whisper.
    Используем ffmpeg напрямую через subprocess.

    Args:
        ogg_path: Путь к исходному OGG файлу

    Returns:
        Путь к сконвертированному WAV файлу
    """
    # Формируем путь к WAV файлу (меняем расширение)
    wav_path = ogg_path.replace(".ogg", ".wav")

    # Вызываем ffmpeg для конвертации:
    # -y              — перезаписать выходной файл без вопросов
    # -i input.ogg    — входной файл
    # -ar 16000       — частота дискретизации 16kHz (стандарт для Whisper)
    # -ac 1           — моно (1 канал)
    # output.wav      — выходной файл
    result = subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", ogg_path,
            "-ar", "16000",
            "-ac", "1",
            wav_path
        ],
        capture_output=True,
        text=True
    )

    # Проверяем, что ffmpeg завершился успешно
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg ошибка: {result.stderr}")

    return wav_path


def cleanup_files(*file_paths: str) -> None:
    """
    Удалить временные файлы после обработки.

    Args:
        file_paths: Пути к файлам для удаления
    """
    for path in file_paths:
        if path and os.path.exists(path):
            os.remove(path)
