<template>
  <div class="attention-analysis">
    <el-card shadow="hover" class="analysis-card">
      <template #header>
        <div class="card-header">
          <h3>注意力分析</h3>
          <div class="header-actions">
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              @change="handleDateChange"
            />
            <el-button type="primary" icon="Refresh" @click="refreshData">
              刷新数据
            </el-button>
          </div>
        </div>
      </template>
      
      <!-- 统计数据 -->
      <div class="stats-section">
        <el-row :gutter="20">
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-label">平均注意力强度</div>
              <div class="stat-value">{{ averageIntensity.toFixed(2) }}</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-label">总专注时间</div>
              <div class="stat-value">{{ totalFocusTime }} 分钟</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-label">专注次数</div>
              <div class="stat-value">{{ focusCount }}</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-label">最高强度</div>
              <div class="stat-value">{{ maxIntensity.toFixed(2) }}</div>
            </div>
          </el-col>
        </el-row>
      </div>
      
      <!-- 图表区域 -->
      <div class="charts-section">
        <el-row :gutter="20">
          <!-- 注意力强度趋势图 -->
          <el-col :span="12">
            <div class="chart-container">
              <h4>注意力强度趋势</h4>
              <div ref="trendChart" class="chart"></div>
            </div>
          </el-col>
          <!-- 注意力分布饼图 -->
          <el-col :span="12">
            <div class="chart-container">
              <h4>注意力分布（按活动类型）</h4>
              <div ref="distributionChart" class="chart"></div>
            </div>
          </el-col>
        </el-row>
      </div>
      
      <!-- 智能建议 -->
      <div class="suggestions-section">
        <h4>智能建议</h4>
        <el-list>
          <el-list-item v-for="(suggestion, index) in suggestions" :key="index">
            <el-icon class="suggestion-icon"><Lightbulb /></el-icon>
            <span>{{ suggestion }}</span>
          </el-list-item>
        </el-list>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue';
import * as echarts from 'echarts';
import { Lightbulb, Refresh } from '@element-plus/icons-vue';
import { useAttentionStore } from '../store/attention';
import api from '../services/api';

const attentionStore = useAttentionStore();
const dateRange = ref([new Date(Date.now() - 7 * 24 * 60 * 60 * 1000), new Date()]);
const trendChart = ref(null);
const distributionChart = ref(null);
let trendChartInstance = null;
let distributionChartInstance = null;

// 初始数据
const averageIntensity = ref(0);
const totalFocusTime = ref(0);
const focusCount = ref(0);
const maxIntensity = ref(0);

const suggestions = ref([]);

// 初始化图表
const initCharts = (data = {}) => {
  // 注意力强度趋势图
  if (trendChart.value) {
    trendChartInstance = echarts.init(trendChart.value);
    
    // 准备趋势图数据
    let xAxisData = [];
    let seriesData = [];
    
    if (data.trendData && data.trendData.length > 0) {
      // 使用实际数据
      xAxisData = data.trendData.map(item => item.date);
      seriesData = data.trendData.map(item => item.intensity);
    } else {
      // 空数据状态
      xAxisData = ['暂无数据'];
      seriesData = [0];
    }
    
    const trendOption = {
      tooltip: {
        trigger: 'axis',
        formatter: '{b}: {c}'
      },
      xAxis: {
        type: 'category',
        data: xAxisData
      },
      yAxis: {
        type: 'value',
        min: 0,
        max: 1,
        axisLabel: {
          formatter: '{value}'
        }
      },
      series: [{
        data: seriesData,
        type: 'line',
        smooth: true,
        itemStyle: {
          color: '#409eff'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.5)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.1)' }
          ])
        }
      }]
    };
    trendChartInstance.setOption(trendOption);
  }
  
  // 注意力分布饼图
  if (distributionChart.value) {
    distributionChartInstance = echarts.init(distributionChart.value);
    
    // 准备饼图数据
    let pieData = [];
    
    if (data.distributionData && data.distributionData.length > 0) {
      // 使用实际数据
      pieData = data.distributionData;
    } else {
      // 空数据状态
      pieData = [{ value: 1, name: '暂无数据' }];
    }
    
    const distributionOption = {
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        right: 10,
        top: 'center'
      },
      series: [{
        type: 'pie',
        radius: '60%',
        center: ['40%', '50%'],
        data: pieData,
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }]
    };
    distributionChartInstance.setOption(distributionOption);
  }
};

// 处理日期范围变化
const handleDateChange = (val) => {
  if (val) {
    // 这里可以根据日期范围重新获取数据
    console.log('日期范围变化:', val);
    // 模拟数据更新
    averageIntensity.value = Math.random() * 0.3 + 0.6;
    totalFocusTime.value = Math.floor(Math.random() * 500) + 1000;
    focusCount.value = Math.floor(Math.random() * 20) + 40;
    maxIntensity.value = Math.random() * 0.2 + 0.8;
  }
};

// 刷新数据
const refreshData = async () => {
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
    
    // 更新本地数据
    updateLocalData(historyResponse.data, analysisResponse.data);
  } catch (error) {
    console.error('刷新注意力数据失败:', error);
  }
};

// 更新本地数据
const updateLocalData = (historyData, analysisData) => {
  // 更新统计数据
  if (historyData.length > 0) {
    // 计算平均强度
    const sum = historyData.reduce((total, record) => total + record.intensity, 0);
    averageIntensity.value = sum / historyData.length;
    
    // 计算总专注时间
    totalFocusTime.value = historyData.reduce((total, record) => total + record.duration, 0);
    
    // 计算专注次数
    focusCount.value = historyData.length;
    
    // 计算最高强度
    maxIntensity.value = Math.max(...historyData.map(record => record.intensity));
  }
  
  // 如果有分析数据，使用分析数据
  if (analysisData) {
    // 这里可以根据分析数据更新图表和建议
    console.log('使用分析数据更新图表和建议');
  }
};

// 监听窗口大小变化，调整图表大小
const handleResize = () => {
  if (trendChartInstance) {
    trendChartInstance.resize();
  }
  if (distributionChartInstance) {
    distributionChartInstance.resize();
  }
};

onMounted(async () => {
  initCharts();
  window.addEventListener('resize', handleResize);
  // 进入页面时获取注意力历史数据
  await refreshData();
});

// 组件卸载时清理
const onUnmounted = () => {
  window.removeEventListener('resize', handleResize);
  if (trendChartInstance) {
    trendChartInstance.dispose();
  }
  if (distributionChartInstance) {
    distributionChartInstance.dispose();
  }
};
</script>

<style scoped>
.attention-analysis {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  color: #303133;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.stats-section {
  margin: 20px 0;
}

.stat-item {
  background-color: #f5f7fa;
  padding: 15px;
  border-radius: 8px;
  text-align: center;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 5px;
}

.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: #303133;
}

.charts-section {
  margin: 20px 0;
}

.chart-container {
  background-color: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  height: 300px;
}

.chart-container h4 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
}

.chart {
  width: 100%;
  height: calc(100% - 30px);
}

.suggestions-section {
  margin-top: 30px;
}

.suggestions-section h4 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
}

.suggestion-icon {
  margin-right: 10px;
  color: #e6a23c;
}
</style>
