import sqlalchemy
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import current_user, login_required

from app.forms.add_card_form import AddCardForm
from app.forms.change_card_form import ChangeCardForm
from app.models.card_views import CardView
from app.models.urls import Url
from app.models.words import Word
from app.models import db_session
from app.services.generators.cards_most_used import first_100_nouns, second_100_nouns, third_100_nouns, first_100_adj, \
    second_100_adj, first_100_verbs, first_50_adv

from app.services.generators.cards_test_generator import generate_card_test

from app.models.most_used_words.nouns import Noun
from app.models.most_used_words.adjective import Adjective
from app.models.most_used_words.verbs import Verb
from app.models.most_used_words.adverbs import Adverb

cards_bp = Blueprint('cards', __name__, template_folder='../templates', static_folder='../static')

ADMIN_IDS = {2, 3}
CARD_MODELS = {'nouns': Noun, 'adjectives': Adjective, 'verbs': Verb, 'adverbs': Adverb, 'words': Word}


def _require_admin():
    if current_user.id not in ADMIN_IDS:
        abort(403)


@cards_bp.route('/add_card', methods=['GET', 'POST'])
@login_required
def add_card():
    _require_admin()
    form = AddCardForm()
    if form.validate_on_submit():
        with db_session.create_session() as db_sess:
            url_card = Url(
                name=form.name.data,
                preview_text=form.preview.data,
                link=form.url.data,
                img=form.img.data,
            )

            db_sess.add(url_card)
            db_sess.commit()
        return redirect(url_for('cards.cards'))
    return render_template('add_card.html',
                           title='Добавить карточку',
                           form=form)


@cards_bp.route('/change_card', methods=['GET', 'POST'])
@login_required
def change_card():
    _require_admin()
    form = ChangeCardForm()
    if form.validate_on_submit():
        with db_session.create_session() as db_sess:
            db_sess.query(Url).filter(Url.name == form.name.data).update({'name': form.new_name.data,
                                                                          'preview_text': form.preview.data,
                                                                          'link': form.url.data,
                                                                          'img': form.img.data})
            db_sess.commit()
        return redirect(url_for('cards.cards'))
    return render_template('change_card.html',
                           title='Изменить карточку',
                           form=form)


@cards_bp.route("/")
def cards():
    with db_session.create_session() as db_sess:
        cards_chooser = db_sess.query(Url).order_by(Url.id).all()
        return render_template("card_chooser.html",
                               items=cards_chooser)


@cards_bp.route("/random/<int:value>")
def random_value_cards(value):
    if value <= 0:
        abort(404)
    with db_session.create_session() as db_sess:
        word_cards = generate_card_test(value, db_sess)

        return render_template("cards.html",
                               word_cards=word_cards,
                               folder='words')


@cards_bp.route("/most_used_nouns/<value>")
def most_used_nouns(value):
    functions = {'first100': first_100_nouns,
                 'second100': second_100_nouns,
                 'third100': third_100_nouns}

    func = functions.get(value)
    if func is None:
        abort(404)

    with db_session.create_session() as db_sess:
        word_cards = func(db_sess)

        return render_template("cards.html",
                               word_cards=word_cards,
                               folder='nouns')

@cards_bp.route("/most_used_adjectives/<value>")
def most_used_adjectives(value):

    functions = {'first100': first_100_adj,
                 'second100': second_100_adj}

    func = functions.get(value)
    if func is None:
        abort(404)

    with db_session.create_session() as db_sess:
        word_cards = func(db_sess)

        return render_template("cards.html",
                               word_cards=word_cards,
                               folder='adjectives')

@cards_bp.route("/most_used_verbs/<value>")
def most_used_verbs(value):

    functions = {'first100': first_100_verbs}

    func = functions.get(value)
    if func is None:
        abort(404)

    with db_session.create_session() as db_sess:
        word_cards = func(db_sess)

        return render_template("cards.html",
                               word_cards=word_cards,
                               folder='verbs')

@cards_bp.route("/most_used_adverbs/<value>")
def most_used_adverbs(value):

    functions = {'first50': first_50_adv}

    func = functions.get(value)
    if func is None:
        abort(404)

    with db_session.create_session() as db_sess:
        word_cards = func(db_sess)

        return render_template("cards.html",
                               word_cards=word_cards,
                               folder='adverbs')


@cards_bp.route("/view/<folder>/<int:card_id>")
def view_single_card(folder, card_id):
    if folder not in CARD_MODELS:
        abort(404)

    with db_session.create_session() as db_sess:
        card = db_sess.get(CARD_MODELS[folder], card_id)
        if not card:
            abort(404)

        # НАДЁЖНЫЙ ТРЕКИНГ: Если пользователь авторизован, записываем просмотр прямо здесь
        if current_user.is_authenticated:
            exists = db_sess.query(CardView).filter(
                CardView.user_id == current_user.id,
                CardView.folder == folder,
                CardView.card_id == card_id
            ).first()

            if not exists:
                try:
                    new_view = CardView(
                        user_id=current_user.id,
                        folder=folder,
                        card_id=card_id
                    )
                    db_sess.add(new_view)
                    db_sess.commit()
                except sqlalchemy.exc.IntegrityError:
                    db_sess.rollback()  # Защита от случайных дубликатов при обновлении страницы

        # Собираем все поля карточки для шаблона
        value = card.value
        part_of_speech = getattr(card, 'part_of_speech', None) or ''
        suffix = getattr(card, 'suffix', None) or ''
        translations = getattr(card, 'translations', None) or []
        examples = getattr(card, 'examples', None) or []
        image_url = getattr(card, 'image_url', None) or ''
        audio_url = getattr(card, 'audio_url', None) or ''

        # Если нет картинки из БД, пробуем статическую по пути папки
        if not image_url or image_url == 'None':
            static_path = f'img/cards/{folder}/{card.id}.jpg'
            image_url = url_for('static', filename=static_path)

        # Для обратной совместимости с шаблоном
        translate = ', '.join(translations) if translations else (card.translate or '')

        return render_template("single_card.html",
                               card=card,
                               folder=folder,
                               value=value,
                               part_of_speech=part_of_speech,
                               suffix=suffix,
                               translations=translations,
                               examples=examples,
                               translate=translate,
                               image_url=image_url,
                               audio=audio_url)


@cards_bp.route("/track_view/<folder>/<int:card_id>", methods=['POST'])
@login_required
def track_view(folder, card_id):
    if folder not in CARD_MODELS:
        abort(404)

    with db_session.create_session() as db_sess:
        card = db_sess.get(CARD_MODELS[folder], card_id)
        if not card:
            abort(404)

        # Проверяем, не смотрел ли пользователь эту карточку ранее
        exists = db_sess.query(CardView).filter(
            CardView.user_id == current_user.id,
            CardView.folder == folder,
            CardView.card_id == card_id
        ).first()

        if not exists:
            try:
                new_view = CardView(
                    user_id=current_user.id,
                    folder=folder,
                    card_id=card_id
                )
                db_sess.add(new_view)
                db_sess.commit()
            except sqlalchemy.exc.IntegrityError:
                db_sess.rollback()  # Защита от гонки условий при быстром двойном клике

    return jsonify({'success': True})

