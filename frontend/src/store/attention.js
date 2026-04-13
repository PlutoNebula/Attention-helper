import { defineStore } from "pinia";

export const useAttentionStore = defineStore("attention", {
  state: () => ({
    // 注意力历史数据
    attentionHistory: [],
    // 注意力分析数据
    analysisData: null,
    // 加载状态
    loading: false,
    // 错误信息
    error: null
  }),
  
  getters: {
    // 获取注意力历史
    getAttentionHistory: (state) => state.attentionHistory,
    // 获取分析数据
    getAnalysisData: (state) => state.analysisData,
    // 获取加载状态
    isLoading: (state) => state.loading,
    // 获取错误信息
    getError: (state) => state.error,
    // 获取今日专注时间
    getTodayFocusTime: (state) => {
      const today = new Date().toDateString();
      return state.attentionHistory
        .filter(record => new Date(record.created_at).toDateString() === today)
        .reduce((total, record) => total + record.duration, 0);
    },
    // 获取平均注意力强度
    getAverageIntensity: (state) => {
      if (state.attentionHistory.length === 0) return 0;
      const sum = state.attentionHistory.reduce((total, record) => total + record.intensity, 0);
      return sum / state.attentionHistory.length;
    }
  },
  
  actions: {
    // 设置注意力历史数据
    setAttentionHistory(data) {
      this.attentionHistory = data;
    },
    
    // 设置分析数据
    setAnalysisData(data) {
      this.analysisData = data;
    },
    
    // 添加注意力记录
    addAttentionRecord(record) {
      this.attentionHistory.unshift(record);
    },
    
    // 记录注意力
    async recordAttention(data) {
      try {
        this.loading = true;
        this.error = null;
        // 这里会在组件中调用API，然后调用addAttentionRecord
        // 暂时留空，由组件处理API调用
      } catch (error) {
        this.error = error.message;
        console.error('记录注意力失败:', error);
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
      this.attentionHistory = [];
      this.analysisData = null;
      this.loading = false;
      this.error = null;
    }
  }
});
