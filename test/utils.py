from typing import Sequence, Any

from sqlalchemy import delete, select


async def clean(model, session, commit=False) -> None:
    q = delete(model)
    await session.execute(q)
    if commit:
        await session.commit()


async def get_all(model, session) -> Sequence[Any]:
    resl = await session.execute(select(model))
    return resl.scalars().all()