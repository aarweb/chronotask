from datetime import date
from typing import Optional
from pydantic import BaseModel
from uuid import UUID
from app.models import EstadoTareaEnum


class TaskBase(BaseModel):
    titulo: str
    descripcion: Optional[str] = None
    fecha_vencimiento: Optional[date] = None
    estado: EstadoTareaEnum = EstadoTareaEnum.pendiente

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    titulo: Optional[str] = None
    descripcion: Optional[str] = None
    fecha_vencimiento: Optional[date] = None
    estado: Optional[EstadoTareaEnum] = None

class TaskResponse(TaskBase):
    id: UUID
    class Config:
        from_attributes = True