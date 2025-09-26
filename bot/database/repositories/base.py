from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.base import Base
from bot.database.connection import session_factory


class BaseRepository:
    table: object = None
    model = None

    def __init__(self, session=None):
        self._provided_session = session  # Внешняя сессия, если передана
        self._local_session = None  # Сессия, созданная самим репозиторием

    @property
    def session(self) -> AsyncSession:
        """Главный геттер для получения текущей сессии"""
        if not hasattr(self, '_active_session'):
            if self._provided_session:
                self._active_session = self._provided_session
            else:
                raise RuntimeError("Session not initialized. Use context manager")
        return self._active_session

    async def __aenter__(self):
        """Инициализация сессии при входе в контекст"""
        if not self._provided_session:
            self._local_session = session_factory()
            self._active_session = self._local_session
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Закрытие сессии при выходе из контекста"""
        if self._local_session:
            await self._local_session.close()
            self._local_session = None
            self._active_session = None

    def add_all(self, entities: list[Base]):
        self.session.add_all(entities)

    def add(self, entity):
        self.session.add(entity)

    async def close_session(self):
        """Явное закрытие сессии"""
        if self._local_session:
            await self._local_session.close()
            self._local_session = None
            self._active_session = None

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    async def get_by_id(self, entity_id: int):
        return await self.session.get(self.model, entity_id)

    async def get_all(self):
        result = await self.session.execute(select(self.model))
        return result.scalars().all()

    async def create(self, data: dict, commit: bool = True):
            new_entity = self.model(**data)
            self.session.add(new_entity)
            await self.session.flush()
            if commit:
                await self.commit()
            await self.session.refresh(new_entity)
            return new_entity


    async def update(self, entity_id: int, data: dict, commit: bool = True):
        entity = await self.get_by_id(entity_id)
        if not entity:
            return None
        for key, value in data.items():
            setattr(entity, key, value)
        await self.session.flush()
        if commit:
            await self.commit()
        await self.session.refresh(entity)
        return entity

    async def delete(self, entity_id: int, commit: bool = True):
        entity = await self.get_by_id(entity_id)
        if not entity:
            return None
        await self.session.delete(entity)
        await self.session.flush()
        if commit:
            await self.commit()
        return True


    async def begin_transaction(self):
        return await self.session.begin()

    async def load(self, data: dict):
        new_entity = self.model(**data)
        return new_entity


    async def create_all(self, models, commit: bool = True):
        self.session.add_all(models)
        await self.session.flush()
        if commit:
            await self.commit()
        for model in models:
            await self.session.refresh(model)
        return models

    async def get_by_field(self, field: str, value):
        stmt = select(self.model).where(getattr(self.model, field) == value)
        return await self._get_first_or_none(stmt)

    async def filter_by(self, **kwargs):
        stmt = select(self.model).filter_by(**kwargs)
        return await self._get_all(stmt)

    async def delete_entity(self, entity, commit: bool = True):
        await self.session.delete(entity)
        await self.session.flush()
        if commit:
            await self.commit()
        return True

    async def get_paginated(self, limit: int = 20, offset: int = 0):
        stmt = select(self.model).limit(limit).offset(offset)
        return await self._get_all(stmt)

    async def exists(self, entity_id: int):
        stmt = select(self.model).where(self.model.id == entity_id)
        return self._get_first_or_none(stmt)

    async def update_by_id(self, entity_id: int, data: dict, commit: bool = True):
        stmt = (
            update(self.model)
            .where(self.model.id == entity_id)
            .values(**data)
            .execution_options(synchronize_session="fetch")
        )
        await self.session.execute(stmt)
        if commit:
            await self.commit()
        return await self.get_by_id(entity_id)

    async def _get_all(self, smtp):
        result = await self.session.execute(smtp)
        return result.scalars().all()

    async def _get_first_or_none(self, smtp):
        result = await self.session.execute(smtp)
        return result.scalars().first()