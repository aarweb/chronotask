import axios from 'axios';
import type { TaskCreate, TaskResponse, TaskUpdate } from '../types';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const apiClient = axios.create({
    baseURL: BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export default {
    async getTasks(mostrarTodas: boolean): Promise<TaskResponse[]> {
        const params = {
            mostrar_todas: mostrarTodas,
            dias_vista: mostrarTodas ? undefined : 14
        };
        const response = await apiClient.get<TaskResponse[]>('/tasks/', { params });
        return response.data;
    },

    async createTask(task: TaskCreate): Promise<TaskResponse> {
        const response = await apiClient.post<TaskResponse>('/tasks/', task);
        return response.data;
    },

    async updateTask(id: string, task: TaskUpdate): Promise<TaskResponse> {
        const response = await apiClient.put<TaskResponse>(`/tasks/${id}`, task);
        return response.data;
    },

    async deleteTask(id: string): Promise<void> {
        await apiClient.delete(`/tasks/${id}`);
    }
};