"""
Модуль распознавания речи на основе Faster-Whisper.
Faster-Whisper — это оптимизированная версия OpenAI Whisper,
которая работает в 4 раза быстрее оригинала.
"""

from faster_whisper import WhisperModel


class SpeechToText:
    """Класс для распознавания речи из аудиофайлов."""

    def __init__(self, model_size: str = "base", device: str = "cpu"):
        """
        Инициализация модели Whisper.

        Args:
            model_size: Размер модели ("tiny", "base", "small", "medium", "large")
                        base — ~150MB, хорошее качество для большинства задач
            device: Устройство для вычислений ("cpu" или "cuda" для GPU)
        """
        # compute_type="int8" ускоряет работу на CPU без заметной потери качества
        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type="int8"
        )

    def transcribe(self, audio_path: str, language: str = "ru") -> str:
        """
        Распознать речь из аудиофайла и вернуть текст.

        Args:
            audio_path: Путь к аудиофайлу в формате WAV
            language: Код языка ("ru" — русский, "en" — английский)
                      Указание языка ускоряет распознавание

        Returns:
            Распознанный текст
        """
        # segments — генератор с сегментами распознанной речи
        # info — информация о распознавании (длительность, язык и т.д.)
        segments, info = self.model.transcribe(
            audio_path,
            language=language,
            beam_size=5  # beam_size влияет на качество (больше = лучше, но медленнее)
        )

        # Собираем текст из всех сегментов в одну строку
        text = " ".join(segment.text for segment in segments)

        # Убираем лишние пробелы по краям
        return text.strip()
