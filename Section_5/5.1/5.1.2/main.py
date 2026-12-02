import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from models import Base, TodoCreate, TodoResponse, TodoTable, TodoUpdate

DATABASE_URL = "postgresql+psycopg://superuser:superpassword@127.0.0.1/postgres"
engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)


async def get_db():
    async with async_session_maker() as session:
        yield session


async def get_todo_or_404(todo_id: int, db: AsyncSession) -> TodoTable:
    result = await db.execute(select(TodoTable).where(TodoTable.id == todo_id))
    todo = result.scalar_one_or_none()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo не найден")
    return todo


@app.post(
    "/todos",
    response_model=TodoResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_todo(todo: TodoCreate, db: AsyncSession = Depends(get_db)):
    db_todo = TodoTable(
        title=todo.title,
        description=todo.description,
        completed=False,
    )
    db.add(db_todo)
    await db.commit()
    await db.refresh(db_todo)
    return db_todo


@app.get("/todos/{todo_id}", response_model=TodoResponse)
async def get_todo(todo_id: int, db: AsyncSession = Depends(get_db)):
    return await get_todo_or_404(todo_id, db)


@app.put("/todos/{todo_id}", response_model=TodoResponse)
@app.post("/todos/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: int,
    todo_update: TodoUpdate,
    db: AsyncSession = Depends(get_db),
):
    db_todo = await get_todo_or_404(todo_id, db)

    if todo_update.title is not None:
        db_todo.title = todo_update.title
    if todo_update.description is not None:
        db_todo.description = todo_update.description
    if todo_update.completed is not None:
        db_todo.completed = todo_update.completed

    await db.commit()
    await db.refresh(db_todo)
    return db_todo


@app.delete("/todos/{todo_id}")
async def delete_todo(todo_id: int, db: AsyncSession = Depends(get_db)):
    db_todo = await get_todo_or_404(todo_id, db)
    await db.delete(db_todo)
    await db.commit()
    return {"message": f"Todo с id={todo_id} успешно удалён"}
