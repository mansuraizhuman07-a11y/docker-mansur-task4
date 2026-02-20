from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app import models, schemas


async def get_tasks(db: AsyncSession, completed: bool | None = None):
    query = select(models.Task)
    if completed is not None:
        query = query.where(models.Task.completed == completed)

    result = await db.execute(query)
    return result.scalars().all()


async def get_task(db: AsyncSession, task_id: int):
    result = await db.execute(
        select(models.Task).where(models.Task.id == task_id)
    )
    return result.scalar_one_or_none()


async def create_task(db: AsyncSession, task: schemas.TaskCreate):
    new_task = models.Task(
        title=task.title,
        description=task.description
    )
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    return new_task


async def update_task(db: AsyncSession, task_id: int, task: schemas.TaskUpdate):
    db_task = await get_task(db, task_id)
    if not db_task:
        return None

    for field, value in task.dict(exclude_unset=True).items():
        setattr(db_task, field, value)

    await db.commit()
    await db.refresh(db_task)
    return db_task


async def delete_task(db: AsyncSession, task_id: int):
    db_task = await get_task(db, task_id)
    if not db_task:
        return False

    await db.delete(db_task)
    await db.commit()
    return True
