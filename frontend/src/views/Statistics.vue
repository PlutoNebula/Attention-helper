<template>
  <div class="statistics-page section-stack">
    <section class="page-hero page-hero--image statistics-hero">
      <div class="page-hero__inner">
        <div>
          <span class="page-hero__eyebrow">Data Review</span>
          <h2 class="page-hero__title">从专注与任务数据里看清节奏变化</h2>
          <p class="page-hero__description">
            通过趋势图、任务完成情况和每日明细，快速回顾最近的状态波动，找到更适合自己的工作模式。
          </p>
        </div>
      </div>
    </section>

    <el-card shadow="hover" class="glass-card statistics-card">
      <div class="statistics-header">
        <div>
          <span class="pill">统计总览</span>
          <h3>历史统计面板</h3>
        </div>
      </div>

      <div class="metric-strip">
        <div class="metric-card">
          <div class="metric-card__label">已完成任务</div>
          <div class="metric-card__value">{{ statisticsData.completed_tasks || 0 }}</div>
        </div>
        <div class="metric-card">
          <div class="metric-card__label">平均专注时长</div>
          <div class="metric-card__value">{{ (statisticsData.average_focus_time || 0).toFixed(1) }} 分钟</div>
        </div>
        <div class="metric-card">
          <div class="metric-card__label">最近 7 天</div>
          <div class="metric-card__value">趋势分析</div>
        </div>
      </div>

      <div class="surface-grid section-stack">
        <section class="glass-section">
          <div class="section-title-row">
            <div>
              <span class="pill">Weekly Trend</span>
              <h4>最近趋势</h4>
            </div>
          </div>
          <div ref="weeklyTrendChart" class="chart"></div>
        </section>

        <section class="glass-section">
          <div class="section-title-row section-title-row--split">
            <div>
              <span class="pill">Detailed Report</span>
              <h4>详细统计报告</h4>
            </div>
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
              @change="fetchDetailedStatistics"
            />
          </div>

          <div class="metric-strip">
            <div class="metric-card">
              <div class="metric-card__label">总任务数</div>
              <div class="metric-card__value">{{ detailedData.task_completion?.total_tasks || 0 }}</div>
            </div>
            <div class="metric-card">
              <div class="metric-card__label">已完成</div>
              <div class="metric-card__value">{{ detailedData.task_completion?.completed_tasks || 0 }}</div>
            </div>
            <div class="metric-card">
              <div class="metric-card__label">待完成</div>
              <div class="metric-card__value">{{ detailedData.task_completion?.pending_tasks || 0 }}</div>
            </div>
            <div class="metric-card">
              <div class="metric-card__label">进行中</div>
              <div class="metric-card__value">{{ detailedData.task_completion?.in_progress_tasks || 0 }}</div>
            </div>
            <div class="metric-card">
              <div class="metric-card__label">完成率</div>
              <div class="metric-card__value">{{ (detailedData.task_completion?.completion_rate || 0).toFixed(1) }}%</div>
            </div>
          </div>

          <div class="surface-grid surface-grid--two">
            <section class="glass-subsection">
              <span class="pill">Focus Pattern</span>
              <h5>专注模式</h5>
              <div ref="focusPatternsChart" class="chart chart--small"></div>
            </section>

            <section class="glass-subsection">
              <span class="pill">Daily Table</span>
              <h5>每日统计</h5>
              <el-table :data="detailedData.daily_stats || []" style="width: 100%">
                <el-table-column prop="date" label="日期" width="120" />
                <el-table-column prop="completed_tasks" label="完成任务数" />
                <el-table-column prop="total_focus_time" label="总专注时长(分钟)" />
                <el-table-column prop="average_focus_time" label="平均专注时长(分钟)" />
                <el-table-column prop="average_intensity" label="平均专注强度" />
              </el-table>
            </section>
          </div>
        </section>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref } from 'vue';
import * as echarts from 'echarts';
import api from '../services/api';
import statisticsHeroImage from '../assets/photos/analytics-desk.jpg';

const statisticsData = ref({});
const detailedData = ref({});
const dateRange = ref([]);

const weeklyTrendChart = ref(null);
const focusPatternsChart = ref(null);
let weeklyTrendChartInstance = null;
let focusPatternsChartInstance = null;

const fetchStatistics = async () => {
  try {
    const response = await api.get('/statistics');
    statisticsData.value = response.data;
    initWeeklyTrendChart(response.data.weekly_trend || []);
  } catch (error) {
    console.error('获取统计概览失败:', error);
  }
};

const fetchDetailedStatistics = async () => {
  if (dateRange.value.length !== 2) return;

  try {
    const [startDate, endDate] = dateRange.value;
    const response = await api.get(`/statistics/detailed?start_date=${startDate}&end_date=${endDate}`);
    detailedData.value = response.data;
    initFocusPatternsChart(response.data.focus_patterns || []);
  } catch (error) {
    console.error('获取详细统计报告失败:', error);
  }
};

const initWeeklyTrendChart = (data = []) => {
  if (!weeklyTrendChart.value) return;

  weeklyTrendChartInstance?.dispose();
  weeklyTrendChartInstance = echarts.init(weeklyTrendChart.value);

  weeklyTrendChartInstance.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['专注时长(分钟)', '完成任务数'] },
    grid: { left: 20, right: 20, bottom: 20, top: 50, containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map((item) => item.date),
      axisLine: { lineStyle: { color: '#d8c3ae' } }
    },
    yAxis: [
      {
        type: 'value',
        name: '数量'
      },
      {
        type: 'value',
        name: '时长(分钟)'
      }
    ],
    series: [
      {
        name: '完成任务数',
        type: 'bar',
        itemStyle: {
          color: '#e6793b',
          borderRadius: [10, 10, 0, 0]
        },
        data: data.map((item) => item.completed_tasks)
      },
      {
        name: '专注时长(分钟)',
        type: 'line',
        yAxisIndex: 1,
        smooth: true,
        symbolSize: 8,
        lineStyle: { color: '#4d86f7', width: 3 },
        itemStyle: { color: '#4d86f7' },
        areaStyle: {
          color: 'rgba(77, 134, 247, 0.12)'
        },
        data: data.map((item) => item.total_focus_time)
      }
    ]
  });
};

const initFocusPatternsChart = (data = []) => {
  if (!focusPatternsChart.value) return;

  focusPatternsChartInstance?.dispose();
  focusPatternsChartInstance = echarts.init(focusPatternsChart.value);

  focusPatternsChartInstance.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['专注时长(分钟)', '平均专注强度'] },
    grid: { left: 20, right: 20, bottom: 20, top: 50, containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map((item) => `${item.hour}:00`),
      axisLine: { lineStyle: { color: '#d8c3ae' } }
    },
    yAxis: [
      {
        type: 'value',
        name: '时长'
      },
      {
        type: 'value',
        name: '强度',
        min: 0,
        max: 1
      }
    ],
    series: [
      {
        name: '专注时长(分钟)',
        type: 'bar',
        itemStyle: {
          color: '#2f9d87',
          borderRadius: [10, 10, 0, 0]
        },
        data: data.map((item) => item.total_focus_time)
      },
      {
        name: '平均专注强度',
        type: 'line',
        yAxisIndex: 1,
        smooth: true,
        symbolSize: 8,
        lineStyle: { color: '#dfab3d', width: 3 },
        itemStyle: { color: '#dfab3d' },
        data: data.map((item) => item.average_intensity)
      }
    ]
  });
};

const handleResize = () => {
  weeklyTrendChartInstance?.resize();
  focusPatternsChartInstance?.resize();
};

onMounted(async () => {
  document.documentElement.style.setProperty('--statistics-hero-image', `url("${statisticsHeroImage}")`);
  window.addEventListener('resize', handleResize);
  await fetchStatistics();

  const endDate = new Date();
  const startDate = new Date();
  startDate.setDate(startDate.getDate() - 6);
  dateRange.value = [
    startDate.toISOString().split('T')[0],
    endDate.toISOString().split('T')[0]
  ];

  await fetchDetailedStatistics();
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  weeklyTrendChartInstance?.dispose();
  focusPatternsChartInstance?.dispose();
});
</script>

<style scoped>
.statistics-hero {
  background-image:
    linear-gradient(120deg, rgba(16, 24, 34, 0.78), rgba(16, 24, 34, 0.28)),
    var(--statistics-hero-image);
  background-size: cover;
  background-position: center;
}

.statistics-hero :deep(.page-hero__eyebrow),
.statistics-hero :deep(.page-hero__title),
.statistics-hero :deep(.page-hero__description),
.statistics-hero :deep(.page-hero__stat) {
  color: #fff;
}

.statistics-hero :deep(.page-hero__stat) {
  background: rgba(255, 255, 255, 0.14);
  border-color: rgba(255, 255, 255, 0.22);
}

.statistics-card {
  padding: 8px;
}

.statistics-header h3,
.section-title-row h4,
.glass-subsection h5 {
  margin: 12px 0 0;
  color: var(--text-main);
}

.glass-section,
.glass-subsection {
  padding: 22px;
  border: 1px solid var(--line-soft);
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.66);
}

.section-title-row {
  margin-bottom: 18px;
}

.section-title-row--split {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.chart {
  width: 100%;
  height: 380px;
}

.chart--small {
  height: 320px;
}

@media (max-width: 768px) {
  .section-title-row--split {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
