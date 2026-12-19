from random import sample
import re

from sqlalchemy.orm import Session

from app.models.words import Word
from app.services.generators.basic_classes import Card


def _extract_komi_words(translate):
    return re.findall(r'[^\[\]\,\']+', translate or '', re.IGNORECASE)


def generate_card_test(n: int, db_sess: Session):
    word_ids = [row[0] for row in db_sess.query(Word.id).all()]
    if not word_ids or n <= 0:
        return

    unique_word_list = sample(word_ids, min(n, len(word_ids)))

    for word_id in unique_word_list:
        parse = db_sess.get(Word, word_id)
        if parse is None:
            continue

        list_kom_words = _extract_komi_words(parse.translate)
        word_kom = list_kom_words[0].strip() if list_kom_words else parse.value

        card = Card(word_kom=word_kom,
                    word_rus=parse.value,
                    suffix=parse.suffix,
                    examples=parse.example,
                    id=word_id,
                    image=parse.image_url or '')

        yield card
