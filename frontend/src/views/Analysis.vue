<template>
  <div class="analysis-page">
    <div class="page-header">
      <h1>注意力分析</h1>
      <p>了解您的注意力模式，优化工作效率</p>
    </div>
    
    <!-- 注意力仪表盘 -->
    <AttentionDashboard />
    
    <!-- 注意力分析 -->
    <AttentionAnalysis />
  </div>
</template>

<script setup>
import { onMounted } from 'vue';
import AttentionDashboard from '../components/AttentionDashboard.vue';
import AttentionAnalysis from '../components/AttentionAnalysis.vue';
import { useAttentionStore } from '../store/attention';
import api from '../services/api';

const attentionStore = useAttentionStore();

// 页面挂载时获取数据
const fetchAttentionData = async () => {
  try {
    // 获取注意力历史数据
    const historyResponse = await api.get('/attention');
    console.log('注意力历史数据:', historyResponse.data);
    
    // 获取注意力分析数据
    const analysisResponse = await api.get('/attention/analysis');
    console.log('注意力分析数据:', analysisResponse.data);
    
    // 存储数据到store
    attentionStore.setAttentionHistory(historyResponse.data);
    attentionStore.setAnalysisData(analysisResponse.data);
  } catch (error) {
    console.error('获取注意力数据失败:', error);
    attentionStore.error = error.message;
  }
};

onMounted(() => {
  fetchAttentionData();
});
</script>

<style scoped>
.analysis-page {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 20px;
}

.page-header {
  margin-bottom: 30px;
  text-align: center;
  padding: 20px 0;
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.page-header h1 {
  margin: 0 0 10px 0;
  color: #303133;
  font-size: 24px;
}

.page-header p {
  margin: 0;
  color: #606266;
  font-size: 16px;
}

/* 组件间距 */
.analysis-page > * {
  margin-bottom: 30px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .analysis-page {
    padding: 10px;
  }
  
  .page-header {
    padding: 15px 0;
  }
  
  .page-header h1 {
    font-size: 20px;
  }
  
  .page-header p {
    font-size: 14px;
  }
}
</style>
