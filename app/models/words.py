import datetime
import sqlalchemy
from sqlalchemy import orm
from .db_session import SqlAlchemyBase


class Word(SqlAlchemyBase):

    __tablename__ = 'word'

    id = sqlalchemy.Column(sqlalchemy.Integer,
                           primary_key=True, autoincrement=True)
    # слово на коми (источник)
    value = sqlalchemy.Column(sqlalchemy.String, index=True)
    # часть речи / грамматическая категория (существительное, глагол и т.д.)
    part_of_speech = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    # перевод (хранится как строковое представление списка, см. parse_list_field)
    translate = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    # суфформы / endings
    suffix = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    # примеры использования (строка-списка)
    example = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    # ссылка на изображение
    image_url = sqlalchemy.Column(sqlalchemy.String, nullable=True, default='')
    # ссылка на аудио (произношение)
    audio_url = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    created_date = sqlalchemy.Column(sqlalchemy.DateTime,
                                     default=datetime.datetime.now)
