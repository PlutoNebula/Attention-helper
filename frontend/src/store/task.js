import { defineStore } from "pinia";
import api from '../services/api';

export const useTaskStore = defineStore("task", {
  state: () => ({
    // 任务列表
    tasks: [],
    // 加载状态
    loading: false,
    // 错误信息
    error: null
  }),
  
  getters: {
    // 获取任务列表
    getTasks: (state) => state.tasks,
    // 获取加载状态
    isLoading: (state) => state.loading,
    // 获取错误信息
    getError: (state) => state.error,
    // 获取未完成任务
    getPendingTasks: (state) => {
      return state.tasks.filter(task => task.status === 'pending');
    },
    // 获取已完成任务
    getCompletedTasks: (state) => {
      return state.tasks.filter(task => task.status === 'completed');
    },
    // 按优先级获取任务
    getTasksByPriority: (state) => (priority) => {
      return state.tasks.filter(task => task.priority === priority);
    }
  },
  
  actions: {
    // 获取任务列表
    async fetchTasks() {
      try {
        this.loading = true;
        this.error = null;
        const response = await api.get('/tasks');
        this.tasks = response.data;
        return response.data;
      } catch (error) {
        this.error = error.message;
        console.error('获取任务失败:', error);
        return [];
      } finally {
        this.loading = false;
      }
    },
    
    // 创建任务
    async createTask(taskData) {
      try {
        this.loading = true;
        this.error = null;
        const response = await api.post('/tasks', taskData);
        this.tasks.unshift(response.data);
        return response.data;
      } catch (error) {
        this.error = error.message;
        console.error('创建任务失败:', error);
        return null;
      } finally {
        this.loading = false;
      }
    },
    
    // 更新任务
    async updateTask(taskId, taskData) {
      try {
        this.loading = true;
        this.error = null;
        const response = await api.put(`/tasks/${taskId}`, taskData);
        const index = this.tasks.findIndex(task => task.id === taskId);
        if (index !== -1) {
          this.tasks[index] = response.data;
        }
        return response.data;
      } catch (error) {
        this.error = error.message;
        console.error('更新任务失败:', error);
        return null;
      } finally {
        this.loading = false;
      }
    },
    
    // 删除任务
    async deleteTask(taskId) {
      try {
        this.loading = true;
        this.error = null;
        await api.delete(`/tasks/${taskId}`);
        this.tasks = this.tasks.filter(task => task.id !== taskId);
        return true;
      } catch (error) {
        this.error = error.message;
        console.error('删除任务失败:', error);
        return false;
      } finally {
        this.loading = false;
      }
    },
    
    // 拆分任务
    async splitTask(taskId, subtasks) {
      try {
        this.loading = true;
        this.error = null;
        const response = await api.post('/tasks/split', {
          task_id: taskId,
          subtasks: subtasks
        });
        // 刷新任务列表
        await this.fetchTasks();
        return response.data;
      } catch (error) {
        this.error = error.message;
        console.error('拆分任务失败:', error);
        return null;
      } finally {
        this.loading = false;
      }
    },
    
    // 清除错误
    clearError() {
      this.error = null;
    },
    
    // 重置状态
    resetState() {
      this.tasks = [];
      this.loading = false;
      this.error = null;
    }
  }
});
