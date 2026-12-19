from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length


class TranslateForm(FlaskForm):
    word = StringField(
        'Слово или фраза',
        validators=[
            DataRequired(message='Введите слово или фразу'),
            Length(max=200, message='Слишком длинный запрос (макс. 200 символов)'),
        ],
        render_kw={
            'placeholder': 'Введите слово или фразу на коми или русском…',
            'class': 'form-control translate-input',
        },
    )
    submit = SubmitField('Перевести', render_kw={'class': 'btn btn-primary translate-button'})
