from flask import Blueprint, render_template, request, redirect, url_for, flash

from app.models import db_session
from app.forms.translate_form import TranslateForm
from app.services.translate_service import translate_text

translate_bp = Blueprint('translate', __name__, template_folder='../templates', static_folder='../static')


@translate_bp.route('/translate', methods=['GET', 'POST'])
def translate():
    form = TranslateForm()
    query = ''
    result = None

    if form.validate_on_submit():
        query = form.word.data.strip()
        return redirect(url_for('translate.translate_word', word=query))

    if request.method == 'GET' and request.args.get('q'):
        query = request.args.get('q', '').strip()
        form.word.data = query

    if query:
        with db_session.create_session() as db_sess:
            result = translate_text(query, db_sess)

    return render_template(
        'translate.html',
        form=form,
        query=query,
        result=result,
        title='Перевод | Коми Шӧрин',
    )


@translate_bp.route('/translate/<path:word>')
def translate_word(word):
    """Прямой доступ по адресу /translate/<слово или фраза>."""
    query = word.strip()
    form = TranslateForm()
    form.word.data = query

    with db_session.create_session() as db_sess:
        result = translate_text(query, db_sess)

    if not result or not result.found_any():
        flash(f'Перевод для «{query}» не найден в словаре.', 'warning')

    return render_template(
        'translate.html',
        form=form,
        query=query,
        result=result,
        title=f'Перевод: {query} | Коми Шӧрин',
    )
