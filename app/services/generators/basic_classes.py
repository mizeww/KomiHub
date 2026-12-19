class Card:
    """
    Карточка слова для изучения.

    Содержит полную лингвистическую информацию:
    слово на коми, перевод, часть речи, суффиксы, примеры, изображение, аудио.
    """

    def __init__(self,
                 id: int,
                 word_kom: str,
                 word_rus: str,
                 part_of_speech: str = '',
                 suffix: str = '',
                 translations: list | None = None,
                 examples: list | None = None,
                 image: str = '',
                 audio: str = ''):
        self.id = id
        self.word_kom = word_kom          # слово на коми
        self.word_rus = word_rus          # слово на русском (оригинал из БД)
        self.part_of_speech = part_of_speech  # часть речи
        self.suffix = suffix              # суффиксы / окончания
        self.translations = translations or []  # все варианты перевода
        self.examples = examples or []          # примеры использования
        self.image = image                # ссылка на изображение
        self.audio = audio                # ссылка на аудио (произношение)

    def primary_translation(self) -> str:
        """Первый вариант перевода."""
        return self.translations[0] if self.translations else self.word_rus

    def all_translations(self) -> str:
        """Все варианты перевода через запятую."""
        return ', '.join(self.translations) if self.translations else self.word_rus
