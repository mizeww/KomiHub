import os

import sqlalchemy as sa
import sqlalchemy.orm as orm
from sqlalchemy import event

SqlAlchemyBase = orm.declarative_base()
__factory = None
__db_file = None


def global_init(db_file):
    global __factory, __db_file

    if not db_file or not db_file.strip():
        raise Exception("Необходимо указать файл базы данных.")

    normalized_db_file = os.path.abspath(db_file.strip())
    if __factory and __db_file == normalized_db_file:
        return

    conn_str = f'sqlite:///{normalized_db_file}?check_same_thread=False'

    # Добавляем принудительный таймаут в 30 секунд на уровне движка
    engine = sa.create_engine(conn_str, echo=False, connect_args={'timeout': 30})

    # Автоматически переводим SQLite в режим WAL при подключении
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.close()

    __factory = orm.sessionmaker(bind=engine)
    __db_file = normalized_db_file

    from . import __all_models
    SqlAlchemyBase.metadata.create_all(engine)

    # Совместимость со старыми базами: добавляем новые колонки, если их нет.
    inspector = sa.inspect(engine)
    for table, columns in (
        ('word', {'part_of_speech', 'audio_url', 'created_date'}),
    ):
        if table in inspector.get_table_names():
            existing = {column['name'] for column in inspector.get_columns(table)}
            missing = columns - existing
            if missing:
                with engine.begin() as connection:
                    for col in missing:
                        connection.execute(
                            sa.text(f'ALTER TABLE {table} ADD COLUMN {col} VARCHAR')
                        )


def create_session() -> orm.Session:
    global __factory
    if __factory is None:
        raise RuntimeError("База данных не инициализирована. Сначала вызовите global_init().")
    return __factory()
