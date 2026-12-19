from flask import Blueprint, render_template
from sqlalchemy import or_

from app.models import db_session
from app.models.words import Word

translate_bp = Blueprint('translate', __name__, template_folder='../templates', static_folder='../static')


def _clean_translation(value):
    return ''.join(ch for ch in (value or '') if ch not in "[]'")


@translate_bp.route('/translate/<word>')
def translate(word):
    needle = word.strip()
    variants = {needle, needle.lower(), needle.capitalize(), needle.upper()}

    with db_session.create_session() as db_sess:
        data1 = db_sess.query(Word).filter(Word.value.in_(variants)).first()
        data2 = db_sess.query(Word).filter(
            or_(*[Word.translate.like(f'%{variant}%') for variant in variants])
        ).first()

        res = ''

        if data1 and data1.translate:
            res = _clean_translation(data1.translate)
        elif data2 and data2.value:
            res = _clean_translation(data2.value)

        if not res:
            res = 'Слово не найдено'

    return render_template("translate.html",
                           word=word,
                           translate=res,
                           title="Коми Шӧрин")
