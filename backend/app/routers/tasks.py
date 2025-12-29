from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from app.database import get_db
from app.schemas import TaskCreate, TaskResponse, TaskUpdate
from sqlalchemy.orm import Session
from app.crud import tasks as crud

router = APIRouter(
    prefix="/tasks",
    tags=['tasks'],
    responses={404: {"status": 404, "descripcion": "No se ha encontrado la tarea"}}
)

@router.post("/", response_model=TaskResponse)
def crear_tarea(task: TaskCreate, db: Session = Depends(get_db)):
    return crud.create_task(db=db, task=task)

@router.delete("/{task_id}")
def borrar_tarea(task_id: UUID, db: Session = Depends(get_db)):
    tarea_borrada = crud.delete_task(db, task_id)
    if tarea_borrada is None:
        raise HTTPException(status_code=404, detail="La tarea no existe")
    
    return {"mensaje": "Tarea eliminada correctamente", "id": task_id}

@router.put("/{task_id}", response_model=TaskResponse)
def editar_tarea(task_id: UUID, task: TaskUpdate, db: Session = Depends(get_db)):
    tarea_actualizada = crud.update_task(db, task_id, task)

    if tarea_actualizada is None:
        raise HTTPException(status_code=404, detail="La tarea no existe")

    return tarea_actualizada

@router.get("/{task_id}", response_model=TaskResponse)
def obtener_tarea(task_id: UUID, db: Session = Depends(get_db)):
    tarea = crud.get_task(db, task_id)
    if tarea is None:
        raise HTTPException(status_code=404, detail="La tarea no existe")
    return tarea

@router.get("/", response_model=List[TaskResponse])
def obtener_tareas(mostrar_todas: bool = Query(
        False, 
        description="Si es True, ignora las fechas y muestra todo."
    ),
    dias_vista: int = Query(
        14, 
        ge=0,
        description="Si mostrar_todas es False, define el rango de días a mostrar (ej: 7 para una semana)."
    ),
    db: Session = Depends(get_db)):
    return crud.get_tasks(db=db, mostrar_todas=mostrar_todas, dias_vista=dias_vista)