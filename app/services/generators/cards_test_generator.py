from random import sample

from sqlalchemy.orm import Session

from app.models.words import Word
from app.services.generators.basic_classes import Card
from app.services.translate_service import parse_list_field, split_komi_variants


def _komi_field(translate: str | None, fallback: str) -> str:
    """Собирает все komi-варианты перевода через '; ', очищенные от нумерации."""
    items = parse_list_field(translate or '')
    variants: list[str] = []
    for item in items:
        variants.extend(split_komi_variants(item))
    return '; '.join(variants) if variants else fallback


def generate_card_test(n: int, db_sess: Session):
    word_ids = [row[0] for row in db_sess.query(Word.id).all()]
    if not word_ids or n <= 0:
        return

    unique_word_list = sample(word_ids, min(n, len(word_ids)))

    for word_id in unique_word_list:
        parse = db_sess.get(Word, word_id)
        if parse is None:
            continue

        word_kom = _komi_field(parse.translate, parse.value)

        translations = parse_list_field(parse.translate)
        examples = parse_list_field(parse.example)

        card = Card(
            id=word_id,
            word_kom=word_kom,
            word_rus=parse.value,
            part_of_speech=parse.part_of_speech or '',
            suffix=parse.suffix or '',
            translations=translations,
            examples=examples,
            image=parse.image_url or '',
            audio=parse.audio_url or '',
        )

        yield card
