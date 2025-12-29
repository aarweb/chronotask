export type EstadoTarea = 'pendiente' | 'en_progreso' | 'completada';

export interface TaskCreate {
    titulo: string;
    descripcion?: string | null;
    fecha_vencimiento?: string | null;
    estado: EstadoTarea;
}

export interface TaskUpdate {
    titulo?: string | null;
    descripcion?: string | null;
    fecha_vencimiento?: string | null;
    estado?: EstadoTarea | null;
}

export interface TaskResponse extends TaskCreate {
    id: string;
}