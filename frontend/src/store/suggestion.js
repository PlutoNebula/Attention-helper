import { defineStore } from 'pinia';
import api from '../services/api';

export const useSuggestionStore = defineStore('suggestion', {
  state: () => ({
    suggestions: {
      workflow: [
        '尝试使用番茄工作法，每25分钟工作后休息5分钟',
        '建议将大型任务拆分为更小的子任务',
        '在上午精力充沛时处理复杂任务'
      ],
      breaks: [
        '长时间工作后，建议休息10-15分钟',
        '每小时站起来活动一下，避免久坐',
        '适当的休息可以提高整体工作效率'
      ],
      priorities: [
        '优先处理截止日期临近的任务',
        '根据任务的重要性和紧急性设置优先级',
        '避免同时处理多个复杂任务'
      ]
    },
    loading: false,
    error: null
  }),
  
  getters: {
    // 获取所有建议的数量
    totalSuggestions: (state) => {
      return state.suggestions.workflow.length + 
             state.suggestions.breaks.length + 
             state.suggestions.priorities.length;
    },
    
    // 按类型分组的建议
    suggestionsByType: (state) => {
      return state.suggestions;
    }
  },
  
  actions: {
    // 获取建议列表
    async fetchSuggestions() {
      this.loading = true;
      this.error = null;
      try {
        const response = await api.get('/suggestions');
        this.suggestions = response.data;
      } catch (error) {
        console.error('获取建议失败:', error);
        this.error = error.message;
      } finally {
        this.loading = false;
      }
    },
    
    // 获取任务相关的建议
    async fetchTaskSuggestions(taskId, context = '') {
      this.loading = true;
      this.error = null;
      try {
        const response = await api.post('/suggestions/task', {
          task_id: taskId,
          context: context
        });
        return response.data;
      } catch (error) {
        console.error('获取任务建议失败:', error);
        this.error = error.message;
        return null;
      } finally {
        this.loading = false;
      }
    }
  }
});