from random import sample

from sqlalchemy.orm import Session

from app.models.words import Word
from app.models.most_used_words.nouns import Noun
from app.services.generators.basic_classes import Card
from app.services.translate_service import parse_list_field, split_komi_variants


def _komi_field(translate: str | None, fallback: str) -> str:
    """Собирает все komi-варианты перевода через '; ', очищенные от нумерации."""
    items = parse_list_field(translate or '')
    variants: list[str] = []
    for item in items:
        variants.extend(split_komi_variants(item))
    return '; '.join(variants) if variants else fallback


def generate_trainer_test(db_sess: Session, n=20):
    word_ids = [row[0] for row in db_sess.query(Word.id).all()]
    if not word_ids or n <= 0:
        return

    unique_word_list = sample(word_ids, min(n, len(word_ids)))

    for word_id in unique_word_list:
        parse = db_sess.get(Word, word_id)
        if parse is None:
            continue

        word_kom = _komi_field(parse.translate, parse.value)

        card = Card(word_kom=word_kom,
                    word_rus=parse.value,
                    suffix=parse.suffix or '',
                    examples=parse.example or '',
                    id=word_id)

        yield card


def generate_trainer_test_nouns(db_sess: Session, n=20):
    noun_ids = [row[0] for row in db_sess.query(Noun.id).all()]
    if not noun_ids or n <= 0:
        return

    unique_word_list = sample(noun_ids, min(n, len(noun_ids)))

    for word_id in unique_word_list:
        parse = db_sess.get(Noun, word_id)
        if parse is None:
            continue

        word_kom = _komi_field(parse.translate, parse.value)

        card = Card(word_kom=word_kom,
                    word_rus=parse.value,
                    id=word_id,
                    suffix='',
                    examples='')

        yield card
