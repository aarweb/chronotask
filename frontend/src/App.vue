<script setup lang="ts">
import { ref, reactive, watch, onMounted } from 'vue';
import taskService from './services/taskService';
import type { TaskResponse, TaskCreate, EstadoTarea } from './types';

// ==========================================
// 1. Estado y Configuración
// ==========================================
const loading = ref(false);
const tasks = ref<TaskResponse[]>([]);
const mostrarTodas = ref(false); // Toggle: false = Focus, true = Backlog

const initialFormState: TaskCreate = {
  titulo: '',
  descripcion: '',
  fecha_vencimiento: '',
  estado: 'pendiente'
};
const newTask = reactive<TaskCreate>({ ...initialFormState });

// ==========================================
// 2. Acciones (Lógica de Negocio)
// ==========================================

const fetchTasks = async () => {
  loading.value = true;
  try {
    tasks.value = await taskService.getTasks(mostrarTodas.value);
  } catch (error: any) {
    console.error("Error fetching tasks:", error);
    if (error.code === "ERR_NETWORK") alert("Error de conexión con el servidor.");
  } finally {
    loading.value = false;
  }
};

const handleSubmit = async () => {
  if (!newTask.titulo.trim()) return;
  try {
    const payload = {
      ...newTask,
      fecha_vencimiento: newTask.fecha_vencimiento || null
    };
    await taskService.createTask(payload);
    Object.assign(newTask, initialFormState);
    await fetchTasks();
  } catch (error) {
    console.error("Error creating task:", error);
  }
};

const deleteTask = async (id: string) => {
  if (!confirm('¿Borrar tarea definitivamente?')) return;
  try {
    await taskService.deleteTask(id);
    await fetchTasks();
  } catch (error) {
    console.error("Error deleting task:", error);
  }
};

// --- LÓGICA DE FLUJO DE ESTADOS ---

// Avanzar: Pendiente -> En Progreso -> Completada
const advanceTask = async (task: TaskResponse) => {
  const nuevoEstado: EstadoTarea = task.estado === 'pendiente' ? 'en_progreso' : 'completada';
  try {
    await taskService.updateTask(task.id, { estado: nuevoEstado });
    await fetchTasks();
  } catch (error) {
    console.error("Error advancing task:", error);
  }
};

// Retroceder: Completada -> En Progreso -> Pendiente
const regressTask = async (task: TaskResponse) => {
  const nuevoEstado: EstadoTarea = task.estado === 'completada' ? 'en_progreso' : 'pendiente';
  try {
    await taskService.updateTask(task.id, { estado: nuevoEstado });
    await fetchTasks();
  } catch (error) {
    console.error("Error regressing task:", error);
  }
};

// ==========================================
// 3. Watchers y Lifecycle
// ==========================================

watch(mostrarTodas, () => {
  fetchTasks();
});

onMounted(() => {
  fetchTasks();
});

// ==========================================
// 4. Utilidades Visuales (Helpers)
// ==========================================

const getStatusBadgeClasses = (status: EstadoTarea) => {
  const base = "inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-bold border uppercase tracking-wide ";
  switch (status) {
    case 'completada': return base + 'bg-emerald-50 text-emerald-700 border-emerald-200';
    case 'en_progreso': return base + 'bg-blue-50 text-blue-700 border-blue-200';
    default: return base + 'bg-slate-100 text-slate-600 border-slate-200';
  }
};

const getBorderColor = (status: EstadoTarea) => {
  switch (status) {
    case 'completada': return 'bg-emerald-500';
    case 'en_progreso': return 'bg-blue-500';
    default: return 'bg-slate-300';
  }
};

const formatDate = (dateString?: string | null) => {
  if (!dateString) return null;
  return new Date(dateString).toLocaleDateString('es-ES', { day: 'numeric', month: 'short' });
};
</script>

<template>
  <div class="min-h-screen bg-slate-50 font-sans text-slate-900 selection:bg-indigo-100 selection:text-indigo-700">

    <header class="bg-white border-b border-slate-200 sticky top-0 z-20 shadow-sm backdrop-blur-lg bg-white/90">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="bg-gradient-to-tr from-indigo-600 to-violet-600 p-2 rounded-lg shadow-lg shadow-indigo-500/20">
            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2">
              </path>
            </svg>
          </div>
          <span class="text-xl font-bold tracking-tight text-slate-800">Chrono<span
              class="text-indigo-600">Task</span></span>
        </div>

        <div class="flex items-center gap-3 bg-slate-100 p-1 rounded-xl border border-slate-200">
          <button @click="mostrarTodas = false"
            class="px-4 py-1.5 rounded-lg text-sm font-medium transition-all duration-200"
            :class="!mostrarTodas ? 'bg-white text-indigo-700 shadow-sm' : 'text-slate-500 hover:text-slate-700'">Focus</button>
          <button @click="mostrarTodas = true"
            class="px-4 py-1.5 rounded-lg text-sm font-medium transition-all duration-200"
            :class="mostrarTodas ? 'bg-white text-indigo-700 shadow-sm' : 'text-slate-500 hover:text-slate-700'">Historial</button>
        </div>
      </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">

        <div class="lg:col-span-4 xl:col-span-3">
          <div
            class="bg-white rounded-2xl shadow-sm border border-slate-200 sticky top-24 transition-all duration-300 hover:shadow-md">
            <div class="p-5 border-b border-slate-100">
              <h2 class="font-semibold text-slate-800 flex items-center gap-2">
                <span class="flex h-2 w-2 rounded-full bg-indigo-500"></span>Nueva Tarea
              </h2>
            </div>

            <form @submit.prevent="handleSubmit" class="p-5">
              <div class="mb-4 space-y-1">
                <label class="text-xs font-semibold text-slate-500 uppercase tracking-wider ml-1">Título</label>
                <input v-model="newTask.titulo" type="text" required
                  class="block w-full rounded-xl border-slate-200 bg-slate-50 focus:bg-white focus:border-indigo-500 focus:ring-indigo-500 text-sm py-2.5 px-3 transition-colors"
                  placeholder="¿Qué necesitas hacer?" />
              </div>

              <div class="mb-4 space-y-1">
                <label class="text-xs font-semibold text-slate-500 uppercase tracking-wider ml-1">Descripción</label>
                <textarea v-model="newTask.descripcion" rows="3"
                  class="block w-full rounded-xl border-slate-200 bg-slate-50 focus:bg-white focus:border-indigo-500 focus:ring-indigo-500 text-sm py-2.5 px-3 resize-none transition-colors"
                  placeholder="Añade detalles opcionales..."></textarea>
              </div>

              <div class="grid grid-cols-2 gap-3 mb-2">
                <div class="space-y-1">
                  <label class="text-xs font-semibold text-slate-500 uppercase tracking-wider ml-1">Fecha</label>
                  <input v-model="newTask.fecha_vencimiento" type="date"
                    class="block w-full rounded-xl border-slate-200 bg-slate-50 focus:bg-white focus:border-indigo-500 focus:ring-indigo-500 text-xs py-2 px-2" />
                </div>
                <div class="space-y-1">
                  <label class="text-xs font-semibold text-slate-500 uppercase tracking-wider ml-1">Estado</label>
                  <select v-model="newTask.estado"
                    class="block w-full rounded-xl border-slate-200 bg-slate-50 focus:bg-white focus:border-indigo-500 focus:ring-indigo-500 text-xs py-2 px-2">
                    <option value="pendiente">Pendiente</option>
                    <option value="en_progreso">En curso</option>
                    <option value="completada">Hecho</option>
                  </select>
                </div>
              </div>

              <div class="mt-8">
                <button type="submit"
                  class="w-full mt-4 bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium py-2 px-4 rounded-xl shadow-md shadow-indigo-500/20 hover:shadow-indigo-500/30 transition-all duration-200 active:scale-[0.98] flex items-center justify-center gap-2">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path>
                  </svg>
                  Crear Tarea
                </button>
              </div>
            </form>
          </div>
        </div>

        <div class="lg:col-span-8 xl:col-span-9">

          <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 gap-5 animate-pulse">
            <div v-for="n in 4" :key="n" class="h-40 bg-white rounded-2xl border border-slate-200"></div>
          </div>

          <div v-else-if="tasks.length === 0"
            class="flex flex-col items-center justify-center py-20 bg-white rounded-2xl border border-dashed border-slate-300">
            <div class="bg-indigo-50 p-4 rounded-full mb-4">
              <svg class="w-10 h-10 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
              </svg>
            </div>
            <h3 class="text-lg font-semibold text-slate-900">Todo al día</h3>
            <p class="text-slate-500 mt-1">No tienes tareas en esta vista. ¡Relájate!</p>
          </div>

          <div v-else class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
            <transition-group name="list">
              <div v-for="task in tasks" :key="task.id"
                class="group relative bg-white rounded-2xl p-5 shadow-sm border border-slate-200 hover:shadow-md hover:border-indigo-100 transition-all duration-200 flex flex-col h-full">
                <div class="absolute left-0 top-4 bottom-4 w-1 rounded-r-md transition-colors duration-300"
                  :class="getBorderColor(task.estado)"></div>

                <div class="pl-3 mb-4 flex-1">
                  <div class="flex justify-between items-start mb-3">
                    <span :class="getStatusBadgeClasses(task.estado)">
                      {{ task.estado.replace('_', ' ') }}
                    </span>
                    <span v-if="task.fecha_vencimiento"
                      class="text-[11px] font-medium text-slate-400 bg-slate-50 px-2 py-1 rounded-md border border-slate-100">
                      {{ formatDate(task.fecha_vencimiento) }}
                    </span>
                  </div>

                  <h3
                    class="text-base font-bold text-slate-800 leading-snug mb-2 group-hover:text-indigo-600 transition-colors">
                    {{ task.titulo }}
                  </h3>
                  <p class="text-sm text-slate-500 line-clamp-3">
                    {{ task.descripcion || 'Sin descripción adicional.' }}
                  </p>
                </div>

                <div
                  class="pl-3 mt-auto pt-4 border-t border-slate-50 flex items-center justify-end gap-2 opacity-100 sm:opacity-0 sm:group-hover:opacity-100 transition-opacity duration-200">

                  <button @click="deleteTask(task.id)"
                    class="p-2 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors mr-auto"
                    title="Eliminar">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                        d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16">
                      </path>
                    </svg>
                  </button>

                  <button v-if="task.estado !== 'pendiente'" @click="regressTask(task)"
                    class="p-2 text-slate-400 hover:text-amber-600 hover:bg-amber-50 rounded-lg transition-colors"
                    :title="task.estado === 'completada' ? 'Reabrir tarea' : 'Poner en espera'">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                        d="M3 10h10a8 8 0 018 8v2M3 10l6 6m-6-6l6-6" />
                    </svg>
                  </button>

                  <button v-if="task.estado !== 'completada'" @click="advanceTask(task)"
                    class="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold uppercase tracking-wide transition-colors"
                    :class="task.estado === 'pendiente' ? 'bg-blue-50 text-blue-700 hover:bg-blue-100 hover:text-blue-800' : 'bg-emerald-50 text-emerald-700 hover:bg-emerald-100 hover:text-emerald-800'">
                    <span v-if="task.estado === 'pendiente'">Empezar</span>
                    <span v-else>Completar</span>
                    <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                        d="M13 7l5 5m0 0l-5 5m5-5H6"></path>
                    </svg>
                  </button>

                </div>
              </div>
            </transition-group>
          </div>
        </div>

      </div>
    </main>
  </div>
</template>

<style scoped>
.list-move,
.list-enter-active,
.list-leave-active {
  transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.list-enter-from,
.list-leave-to {
  opacity: 0;
  transform: translateY(20px);
}

.list-leave-active {
  position: absolute;
  width: 100%;
}
</style>