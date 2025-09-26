from sqlalchemy import event
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from bot.initial import settings

# Создание движка и фабрики сессий
engine = create_async_engine(
    url=settings.get_database_url(),
    echo=settings.DEBUG == True,  # Включает логирование SQL-запросов (для отладки)
    pool_pre_ping=True  # Проверяет соединение перед использованием
)

session_factory = async_sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=AsyncSession
)

# Настройка колляции NOCASE при подключении к базе данных
@event.listens_for(engine.sync_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """
    Настройка подключения к SQLite.
    """
    # Устанавливаем необходимые PRAGMA
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA encoding = 'UTF-8';")
    cursor.execute("PRAGMA case_sensitive_like = OFF;")  # Для регистронезависимого LIKE
    cursor.close()