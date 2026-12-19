from random import sample
import re

from sqlalchemy.orm import Session
from app.models.words import Word
from app.models.most_used_words.nouns import Noun
from app.services.generators.basic_classes import Card


def _extract_komi_words(translate):
    return re.findall(r'[^\[\]\,\']+', translate or '', re.IGNORECASE)


def generate_trainer_test(db_sess: Session, n=20):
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

        list_kom_words = _extract_komi_words(parse.translate)
        word_kom = list_kom_words[0].strip() if list_kom_words else parse.value

        card = Card(word_kom=word_kom,
                    word_rus=parse.value,
                    id=word_id,
                    suffix='',
                    examples='')

        yield card
