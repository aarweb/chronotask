import uuid
import enum
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Date, String, UUID, DateTime, Enum, Text, Uuid


class EstadoTareaEnum(enum.Enum):
    pendiente = "pendiente"
    en_progreso = "en_progreso"
    completada = "completada"


Base = declarative_base()


class Tarea(Base):
    __tablename__ = "tasks"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    titulo = Column(String(255), nullable=False)
    descripcion = Column(Text)
    fecha_vencimiento = Column(Date)

    estado = Column(Enum(EstadoTareaEnum),
                    default=EstadoTareaEnum.pendiente, nullable=False)
