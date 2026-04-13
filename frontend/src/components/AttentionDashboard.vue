<template>
  <div class="attention-dashboard">
    <el-card shadow="hover" class="dashboard-card">
      <template #header>
        <div class="card-header">
          <h3>注意力仪表盘</h3>
          <el-button type="primary" @click="openRecordDialog">
            记录注意力
          </el-button>
        </div>
      </template>
      
      <!-- 注意力状态 -->
      <div class="status-section">
        <div class="status-card" :class="attentionStatusClass">
          <div class="status-icon">
            <el-icon v-if="attentionStatus === 'high'" class="high-icon"><Sunny /></el-icon>
            <el-icon v-else-if="attentionStatus === 'medium'" class="medium-icon"><Cloudy /></el-icon>
            <el-icon v-else class="low-icon"><WarningFilled /></el-icon>
          </div>
          <div class="status-content">
            <div class="status-title">当前注意力状态</div>
            <div class="status-value">{{ attentionStatusText }}</div>
            <div class="status-desc">{{ attentionStatusDesc }}</div>
          </div>
        </div>
      </div>
      
      <!-- 今日注意力趋势 -->
      <div class="trend-section">
        <h4>今日注意力分布</h4>
        <div ref="todayTrendChart" class="chart"></div>
      </div>
      
      <!-- 统计概览 -->
      <div class="overview-section">
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="overview-card">
              <div class="overview-icon focus-icon">
                <el-icon><Timer /></el-icon>
              </div>
              <div class="overview-content">
                <div class="overview-label">今日专注时间</div>
                <div class="overview-value">{{ todayFocusTime }} 分钟</div>
              </div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="overview-card">
              <div class="overview-icon average-icon">
                <el-icon><DataAnalysis /></el-icon>
              </div>
              <div class="overview-content">
                <div class="overview-label">平均强度</div>
                <div class="overview-value">{{ averageIntensity.toFixed(2) }}</div>
              </div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="overview-card">
              <div class="overview-icon peak-icon">
                <el-icon><Star /></el-icon>
              </div>
              <div class="overview-content">
                <div class="overview-label">巅峰时段</div>
                <div class="overview-value">{{ peakTime }}</div>
              </div>
            </div>
          </el-col>
        </el-row>
      </div>
      
      <!-- 最近记录 -->
      <div class="recent-section">
        <h4>最近注意力记录</h4>
        <el-table :data="recentRecords" stripe style="width: 100%">
          <el-table-column prop="time" label="时间" width="180" />
          <el-table-column prop="duration" label="持续时间" width="100" />
          <el-table-column prop="intensity" label="强度" width="100" />
          <el-table-column prop="activity" label="活动" />
        </el-table>
      </div>
    </el-card>
    
    <!-- 记录注意力对话框 -->
    <el-dialog
      v-model="recordDialogVisible"
      title="记录注意力"
      width="500px"
    >
      <el-form :model="recordForm" label-width="100px">
        <el-form-item label="持续时间（分钟）">
          <el-input-number v-model="recordForm.duration" :min="1" :max="180" />
        </el-form-item>
        <el-form-item label="注意力强度">
          <el-slider v-model="recordForm.intensity" :min="0" :max="1" :step="0.1" />
          <div class="slider-value">{{ recordForm.intensity.toFixed(1) }}</div>
        </el-form-item>
        <el-form-item label="活动类型">
          <el-select v-model="recordForm.activity" placeholder="请选择活动类型">
            <el-option label="编程" value="coding" />
            <el-option label="阅读" value="reading" />
            <el-option label="会议" value="meeting" />
            <el-option label="写作" value="writing" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="记录时间">
          <el-date-picker
            v-model="recordForm.created_at"
            type="datetime"
            placeholder="选择日期时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DDTHH:mm:ss"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="recordDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="recordAttention">记录</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import * as echarts from 'echarts';
import { Sunny, Cloudy, WarningFilled, Timer, DataAnalysis, Star } from '@element-plus/icons-vue';
import { useAttentionStore } from '../store/attention';
import api from '../services/api';

const attentionStore = useAttentionStore();
const todayTrendChart = ref(null);
let trendChartInstance = null;
const recordDialogVisible = ref(false);

// 初始数据
const todayFocusTime = ref(0);
const averageIntensity = ref(0);
const peakTime = ref('暂无数据');

// 计算注意力状态
const attentionStatus = computed(() => {
  if (averageIntensity.value >= 0.8) {
    return 'high';
  } else if (averageIntensity.value >= 0.5) {
    return 'medium';
  } else {
    return 'low';
  }
});

const recentRecords = ref([]);

// 记录表单
const recordForm = ref({
  duration: 30,
  intensity: 0.7,
  activity: 'coding',
  created_at: new Date().toISOString().slice(0, 19)
});

// 计算属性
const attentionStatusText = computed(() => {
  switch (attentionStatus.value) {
    case 'high': return '高度集中';
    case 'medium': return '中等集中';
    case 'low': return '注意力分散';
    default: return '未知';
  }
});

const attentionStatusDesc = computed(() => {
  switch (attentionStatus.value) {
    case 'high': return '您当前注意力高度集中，适合处理复杂任务';
    case 'medium': return '您的注意力处于中等水平，可以处理常规任务';
    case 'low': return '您的注意力较为分散，建议适当休息';
    default: return '';
  }
});

const attentionStatusClass = computed(() => {
  return `status-${attentionStatus.value}`;
});

// 初始化今日注意力分布饼图
const initTodayTrendChart = (data = []) => {
  if (todayTrendChart.value) {
    trendChartInstance = echarts.init(todayTrendChart.value);
    
    // 准备饼图数据
    let pieData = [];
    
    if (data.length > 0) {
      // 按强度区间分组
      const highIntensity = data.filter(item => item.intensity >= 0.8).length;
      const mediumIntensity = data.filter(item => item.intensity >= 0.5 && item.intensity < 0.8).length;
      const lowIntensity = data.filter(item => item.intensity < 0.5).length;
      
      pieData = [
        { value: highIntensity, name: '高度集中' },
        { value: mediumIntensity, name: '中等集中' },
        { value: lowIntensity, name: '注意力分散' }
      ];
    } else {
      // 空数据状态
      pieData = [
        { value: 1, name: '暂无数据' }
      ];
    }
    
    const option = {
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'horizontal',
        bottom: 10,
        data: data.length > 0 ? ['高度集中', '中等集中', '注意力分散'] : ['暂无数据']
      },
      series: [
        {
          name: '注意力状态',
          type: 'pie',
          radius: ['40%', '70%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 10,
            borderColor: '#fff',
            borderWidth: 2
          },
          label: {
            show: false,
            position: 'center'
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 20,
              fontWeight: 'bold'
            }
          },
          labelLine: {
            show: false
          },
          data: pieData,
          color: ['#67c23a', '#e6a23c', '#f56c6c']
        }
      ]
    };
    trendChartInstance.setOption(option);
  }
};

// 打开记录对话框
const openRecordDialog = () => {
  recordDialogVisible.value = true;
};

// 记录注意力数据
const recordAttention = async () => {
  try {
    // 调用API记录注意力数据
    const response = await api.post('/attention', {
      duration: recordForm.value.duration,
      intensity: recordForm.value.intensity,
      activity: recordForm.value.activity,
      created_at: recordForm.value.created_at
    });
    
    // 关闭对话框
    recordDialogVisible.value = false;
    
    // 刷新数据
    console.log('注意力记录成功:', response.data);
    await refreshAttentionData();
  } catch (error) {
    console.error('记录注意力失败:', error);
  }
};

// 刷新注意力数据
const refreshAttentionData = async () => {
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
    updateLocalData(historyResponse.data);
    
    // 初始化饼图，使用真实数据
    initTodayTrendChart(historyResponse.data);
  } catch (error) {
    console.error('刷新注意力数据失败:', error);
  }
};

// 更新本地数据
const updateLocalData = (historyData) => {
  // 更新今日专注时间
  const today = new Date().toDateString();
  todayFocusTime.value = historyData
    .filter(record => new Date(record.created_at).toDateString() === today)
    .reduce((total, record) => total + record.duration, 0);
  
  // 更新平均强度
  if (historyData.length > 0) {
    const sum = historyData.reduce((total, record) => total + record.intensity, 0);
    averageIntensity.value = sum / historyData.length;
  }
  
  // 更新最近记录
  if (historyData.length > 0) {
    recentRecords.value = historyData.slice(0, 4).map(record => ({
      time: new Date(record.created_at).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
      duration: `${record.duration}分钟`,
      intensity: record.intensity.toFixed(1),
      activity: record.activity
    }));
  }
};

// 监听窗口大小变化
const handleResize = () => {
  if (trendChartInstance) {
    trendChartInstance.resize();
  }
};

onMounted(async () => {
  window.addEventListener('resize', handleResize);
  // 进入页面时获取注意力历史数据并初始化图表
  await refreshAttentionData();
});

// 组件卸载时清理
const onUnmounted = () => {
  window.removeEventListener('resize', handleResize);
  if (trendChartInstance) {
    trendChartInstance.dispose();
  }
};
</script>

<style scoped>
.attention-dashboard {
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

.status-section {
  margin: 20px 0;
}

.status-card {
  padding: 30px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  transition: all 0.3s;
}

.status-high {
  background-color: #f0f9eb;
  border: 1px solid #e1f5d8;
}

.status-medium {
  background-color: #fefce8;
  border: 1px solid #fdf6ec;
}

.status-low {
  background-color: #fef0f0;
  border: 1px solid #fde2e2;
}

.status-icon {
  font-size: 48px;
  margin-right: 30px;
}

.high-icon {
  color: #67c23a;
}

.medium-icon {
  color: #e6a23c;
}

.low-icon {
  color: #f56c6c;
}



.status-content {
  flex: 1;
}

.status-title {
  font-size: 16px;
  color: #909399;
  margin-bottom: 5px;
}

.status-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 5px;
}

.status-desc {
  font-size: 14px;
  color: #606266;
}

.trend-section {
  margin: 30px 0;
}

.trend-section h4 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
}

.chart {
  width: 100%;
  height: 250px;
  background-color: #f5f7fa;
  border-radius: 8px;
  padding: 20px;
}

.overview-section {
  margin: 30px 0;
}

.overview-card {
  background-color: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  transition: all 0.3s;
}

.overview-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
}

.overview-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20px;
  font-size: 20px;
}

.focus-icon {
  background-color: #ecf5ff;
  color: #409eff;
}

.average-icon {
  background-color: #f0f9eb;
  color: #67c23a;
}

.peak-icon {
  background-color: #fefce8;
  color: #e6a23c;
}

.overview-content {
  flex: 1;
}

.overview-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 5px;
}

.overview-value {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
}

.recent-section {
  margin-top: 30px;
}

.recent-section h4 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
}

.slider-value {
  text-align: center;
  margin-top: 10px;
  color: #606266;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
}
</style>
