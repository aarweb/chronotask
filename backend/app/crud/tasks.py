from datetime import date, timedelta
from uuid import UUID
from app.schemas import TaskCreate,  TaskUpdate
from sqlalchemy.orm import Session
from app.models import Tarea

def create_task(db: Session, task: TaskCreate):
    task_data = task.model_dump()

    new_task = Tarea(**task_data)

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task

def delete_task(db: Session, task_id: UUID):
    task = db.query(Tarea).filter(Tarea.id == task_id).first()

    if task:
        db.delete(task)
        db.commit()
    return task

def update_task(db: Session, task_id: UUID, task: TaskUpdate):
    db_task = db.query(Tarea).filter(Tarea.id == task_id).first()

    if not db_task:
        return None
    
    datos_task = task.model_dump(exclude_unset=True) 

    for key, value in datos_task.items():
        setattr(db_task, key, value)
    
    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    return db_task

def get_task(db: Session, task_id: UUID):
    return db.query(Tarea).filter(Tarea.id == task_id).first()

def get_tasks(db: Session, mostrar_todas: bool, dias_vista):
    query = db.query(Tarea)
    if not mostrar_todas:
        hoy = date.today()
        limite = hoy + timedelta(days=dias_vista)

        query = query.filter(
            Tarea.fecha_vencimiento >= hoy,
            Tarea.fecha_vencimiento <= limite
        )
    
    query = query.order_by(Tarea.fecha_vencimiento)

    return query.all()