<template>
  <div class="dashboard-page section-stack">
    <section class="hero-section">
      <div class="hero-copy">
        <span class="hero-badge">Focus Workspace</span>
        <h1>欢迎回来，{{ userStore.userName || '用户' }}</h1>
        <p class="hero-description">
          今天是 {{ today }}。把任务、专注和节奏放到同一个视图里，开始一个更轻盈也更高效的工作日。
        </p>

        <div class="hero-actions">
          <el-button type="primary" size="large" round @click="navigateTo('/tasks')">
            查看任务清单
          </el-button>
          <el-button plain size="large" round @click="navigateTo('/pomodoro')">
            开始番茄钟
          </el-button>
        </div>

        <div class="hero-highlights">
          <div class="highlight-pill dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/analysis')" @keydown.enter.prevent="navigateTo('/analysis')" @keydown.space.prevent="navigateTo('/analysis')">
            <span class="highlight-label">今日专注</span>
            <strong>{{ todayFocusTime }} 分钟</strong>
          </div>
          <div class="highlight-pill dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/tasks')" @keydown.enter.prevent="navigateTo('/tasks')" @keydown.space.prevent="navigateTo('/tasks')">
            <span class="highlight-label">待办任务</span>
            <strong>{{ pendingTasks }} 项</strong>
          </div>
          <div class="highlight-pill dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/suggestions')" @keydown.enter.prevent="navigateTo('/suggestions')" @keydown.space.prevent="navigateTo('/suggestions')">
            <span class="highlight-label">新建议</span>
            <strong>{{ newSuggestions }} 条</strong>
          </div>
        </div>
      </div>

      <div class="hero-visual">
        <div class="hero-image-panel hero-image-panel--photo">
          <img :src="dashboardPhoto" alt="专注办公桌高清照片" class="hero-image hero-image--cover" />
          <div class="hero-image-badge">
            <span>Workspace Mood</span>
            <strong>Modern Focus</strong>
          </div>
        </div>
        <div class="hero-image-panel hero-image-panel--floating">
          <img :src="heroIllustration" alt="专注工作台插画" class="hero-image" />
        </div>
        <div class="floating-card floating-card-top dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/analysis')" @keydown.enter.prevent="navigateTo('/analysis')" @keydown.space.prevent="navigateTo('/analysis')">
          <span>专注强度</span>
          <strong>{{ attentionStats.averageIntensity }}%</strong>
        </div>
        <div class="floating-card floating-card-bottom dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/analysis')" @keydown.enter.prevent="navigateTo('/analysis')" @keydown.space.prevent="navigateTo('/analysis')">
          <span>今日会话</span>
          <strong>{{ attentionStats.focusCount }} 次</strong>
        </div>
      </div>
    </section>

    <section class="overview-section">
      <el-row :gutter="20">
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card shadow="hover" class="overview-card dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/analysis')" @keydown.enter.prevent="navigateTo('/analysis')" @keydown.space.prevent="navigateTo('/analysis')">
            <div class="overview-item">
              <div class="overview-icon attention-icon">
                <el-icon><DataAnalysis /></el-icon>
              </div>
              <div class="overview-content">
                <h3>今日专注</h3>
                <p v-if="loading"><el-icon class="is-loading"><Loading /></el-icon></p>
                <p v-else>{{ todayFocusTime }} 分钟</p>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card shadow="hover" class="overview-card dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/tasks')" @keydown.enter.prevent="navigateTo('/tasks')" @keydown.space.prevent="navigateTo('/tasks')">
            <div class="overview-item">
              <div class="overview-icon task-icon">
                <el-icon><List /></el-icon>
              </div>
              <div class="overview-content">
                <h3>待办任务</h3>
                <p v-if="loading"><el-icon class="is-loading"><Loading /></el-icon></p>
                <p v-else>{{ pendingTasks }} 项</p>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card shadow="hover" class="overview-card overview-card--accent dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/pomodoro')" @keydown.enter.prevent="navigateTo('/pomodoro')" @keydown.space.prevent="navigateTo('/pomodoro')">
            <div class="overview-item">
              <div class="overview-icon pomodoro-icon">
                <el-icon><Timer /></el-icon>
              </div>
              <div class="overview-content">
                <h3>番茄钟</h3>
                <p>进入专注模式</p>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card shadow="hover" class="overview-card dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/suggestions')" @keydown.enter.prevent="navigateTo('/suggestions')" @keydown.space.prevent="navigateTo('/suggestions')">
            <div class="overview-item">
              <div class="overview-icon suggestion-icon">
                <el-icon><MagicStick /></el-icon>
              </div>
              <div class="overview-content">
                <h3>新建议</h3>
                <p v-if="loading"><el-icon class="is-loading"><Loading /></el-icon></p>
                <p v-else>{{ newSuggestions }} 条</p>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </section>

    <section class="content-grid">
      <el-row :gutter="20">
        <el-col :xs="24" :xl="14">
          <el-card shadow="hover" class="panel-card panel-card--attention">
            <template #header>
              <div class="card-header">
                <div>
                  <p class="card-eyebrow">注意力分析</p>
                  <h3>今天的专注状态</h3>
                </div>
                <el-button type="primary" plain @click="navigateTo('/analysis')">
                  查看详情
                </el-button>
              </div>
            </template>

            <div class="attention-panel">
              <div class="attention-stats">
                <div class="stat-item">
                  <span class="stat-label">平均专注度</span>
                  <strong class="stat-value">{{ attentionStats.averageIntensity }}%</strong>
                </div>
                <div class="stat-item">
                  <span class="stat-label">今日时长</span>
                  <strong class="stat-value">{{ attentionStats.todayFocusTime }}</strong>
                </div>
                <div class="stat-item">
                  <span class="stat-label">专注次数</span>
                  <strong class="stat-value">{{ attentionStats.focusCount }}</strong>
                </div>
              </div>

              <div class="trend-panel">
                <div class="trend-header">
                  <h4>最近 6 次专注趋势</h4>
                  <span>越高表示状态越稳定</span>
                </div>
                <div class="trend-chart">
                  <div
                    v-for="(value, index) in focusTrend"
                    :key="index"
                    class="trend-column"
                  >
                    <div class="trend-bar" :style="{ height: `${value}%` }"></div>
                    <span>{{ index + 1 }}</span>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :xs="24" :xl="10">
          <el-card shadow="hover" class="panel-card">
            <template #header>
              <div class="card-header">
                <div>
                  <p class="card-eyebrow">任务动态</p>
                  <h3>最近任务</h3>
                </div>
                <el-button type="primary" plain @click="navigateTo('/tasks')">
                  查看全部
                </el-button>
              </div>
            </template>

            <div v-if="recentTasks.length" class="task-list">
              <div v-for="(task, index) in recentTasks" :key="index" class="task-item dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/tasks')" @keydown.enter.prevent="navigateTo('/tasks')" @keydown.space.prevent="navigateTo('/tasks')">
                <div class="task-item__main">
                  <div class="task-title">{{ task.title }}</div>
                  <div class="task-time">{{ task.time }}</div>
                </div>
                <div class="task-meta">
                  <span class="task-status" :class="task.status">{{ task.statusText }}</span>
                  <span class="task-priority" :class="task.priority">{{ task.priorityText }}</span>
                </div>
              </div>
            </div>
            <el-empty v-else description="还没有任务，先去创建一个吧" :image-size="120" />
          </el-card>
        </el-col>
      </el-row>
    </section>

    <section class="suggestions-section">
      <el-card shadow="hover" class="panel-card">
        <template #header>
          <div class="card-header">
            <div>
              <p class="card-eyebrow">智能建议</p>
              <h3>今天可以这样安排</h3>
            </div>
            <el-button type="primary" plain @click="navigateTo('/suggestions')">
              查看全部
            </el-button>
          </div>
        </template>

        <el-row :gutter="20">
          <el-col :xs="24" :md="8">
            <div class="suggestion-item suggestion-item--blue dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/tasks')" @keydown.enter.prevent="navigateTo('/tasks')" @keydown.space.prevent="navigateTo('/tasks')">
              <div class="suggestion-icon">
                <el-icon><TrendCharts /></el-icon>
              </div>
              <div>
                <h4>先处理关键任务</h4>
                <p>优先推进最影响结果的事项，把高耗能任务安排在注意力最集中的时段。</p>
              </div>
            </div>
          </el-col>

          <el-col :xs="24" :md="8">
            <div class="suggestion-item suggestion-item--gold dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/pomodoro')" @keydown.enter.prevent="navigateTo('/pomodoro')" @keydown.space.prevent="navigateTo('/pomodoro')">
              <div class="suggestion-icon">
                <el-icon><Lightning /></el-icon>
              </div>
              <div>
                <h4>保持节奏切换</h4>
                <p>每 25 到 40 分钟安排一次短休息，让后续专注状态更稳定、恢复更快。</p>
              </div>
            </div>
          </el-col>

          <el-col :xs="24" :md="8">
            <div class="suggestion-item suggestion-item--green dashboard-link-card" role="button" tabindex="0" @click="navigateTo('/tasks')" @keydown.enter.prevent="navigateTo('/tasks')" @keydown.space.prevent="navigateTo('/tasks')">
              <div class="suggestion-icon">
                <el-icon><Opportunity /></el-icon>
              </div>
              <div>
                <h4>减少任务堆积</h4>
                <p>把复杂任务拆成更小步骤，先完成一个清晰起点，会比等待完整大块时间更有效。</p>
              </div>
            </div>
          </el-col>
        </el-row>
      </el-card>
    </section>

    <section class="quick-actions">
      <el-card shadow="hover" class="panel-card quick-actions-shell">
        <div class="quick-actions-layout">
          <div class="quick-actions-intro">
            <p class="card-eyebrow">快捷入口</p>
            <h3>常用功能一键到达</h3>
            <p class="quick-actions-description">
              把最常用的几个模块整理成一个操作面板，减少来回找页面的成本，进入状态会更快。
            </p>
            <div class="quick-actions-tags">
              <span>{{ quickActionItems.length }} 个常用入口</span>
              <span>覆盖任务、专注、建议与复盘</span>
            </div>
          </div>

          <div class="quick-actions-grid">
            <button
              v-for="item in quickActionItems"
              :key="item.path"
              type="button"
              class="quick-action-tile"
              @click="navigateTo(item.path)"
            >
              <div class="quick-action-tile__icon" :class="item.tone">
                <el-icon><component :is="item.icon" /></el-icon>
              </div>
              <div class="quick-action-tile__body">
                <strong>{{ item.title }}</strong>
                <span>{{ item.description }}</span>
              </div>
              <span class="quick-action-tile__meta">{{ item.meta }}</span>
            </button>
          </div>
        </div>
      </el-card>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import {
  DataAnalysis,
  Histogram,
  Lightning,
  List,
  Loading,
  MagicStick,
  Opportunity,
  Tickets,
  Timer,
  TrendCharts
} from '@element-plus/icons-vue';
import api from '../services/api';
import heroIllustration from '../assets/dashboard-hero.svg';
import dashboardPhoto from '../assets/photos/dashboard-workspace.jpg';
import { useUserStore } from '../store/user';

const router = useRouter();
const userStore = useUserStore();

const today = computed(() => {
  const date = new Date();
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    weekday: 'long'
  });
});

const todayFocusTime = ref(0);
const pendingTasks = ref(0);
const newSuggestions = ref(0);
const loading = ref(true);

const attentionStats = ref({
  averageIntensity: 85,
  todayFocusTime: '2.5h',
  focusCount: 12
});

const focusTrend = ref([60, 85, 70, 90, 75, 80]);
const recentTasks = ref([]);
const quickActionItems = [
  {
    title: '任务管理',
    description: '查看清单、安排优先级',
    meta: 'Tasks',
    path: '/tasks',
    icon: Tickets,
    tone: 'quick-action-tile__icon--orange'
  },
  {
    title: '番茄钟',
    description: '立即进入专注计时',
    meta: 'Focus',
    path: '/pomodoro',
    icon: Timer,
    tone: 'quick-action-tile__icon--gold'
  },
  {
    title: '专注分析',
    description: '查看状态与趋势变化',
    meta: 'Insight',
    path: '/analysis',
    icon: DataAnalysis,
    tone: 'quick-action-tile__icon--blue'
  },
  {
    title: '智能建议',
    description: '获取当天行动建议',
    meta: 'Ideas',
    path: '/suggestions',
    icon: MagicStick,
    tone: 'quick-action-tile__icon--green'
  },
  {
    title: '统计报告',
    description: '回顾整体表现与数据',
    meta: 'Report',
    path: '/statistics',
    icon: Histogram,
    tone: 'quick-action-tile__icon--rose'
  }
];

const navigateTo = (path) => {
  if (router.currentRoute.value.path === path) {
    return;
  }

  router.push(path);
};

const mapTaskStatus = (status) => {
  switch (status) {
    case 'completed':
      return { status: 'completed', statusText: '已完成' };
    case 'in_progress':
      return { status: 'in-progress', statusText: '进行中' };
    default:
      return { status: 'pending', statusText: '待处理' };
  }
};

const mapTaskPriority = (priority) => {
  switch (priority) {
    case 'high':
      return { priority: 'high', priorityText: '高优先级' };
    case 'medium':
      return { priority: 'medium', priorityText: '中优先级' };
    default:
      return { priority: 'low', priorityText: '低优先级' };
  }
};

const fetchDashboardData = async () => {
  try {
    loading.value = true;

    const [attentionResponse, tasksResponse] = await Promise.all([
      api.get('/attention'),
      api.get('/tasks')
    ]);

    const attentionData = attentionResponse.data || [];
    const currentDay = new Date().toDateString();
    const todayAttention = attentionData.filter((item) => {
      return new Date(item.created_at).toDateString() === currentDay;
    });

    todayFocusTime.value = todayAttention.reduce((total, item) => total + (item.duration || 0), 0);

    if (todayAttention.length > 0) {
      const averageIntensity = Math.round(0.78 * 100);
      const totalMinutes = todayAttention.reduce((total, item) => total + (item.duration || 0), 0);
      const hours = (totalMinutes / 60).toFixed(1);

      attentionStats.value = {
        averageIntensity,
        todayFocusTime: `${hours}h`,
        focusCount: todayAttention.length
      };

      focusTrend.value = Array.from({ length: 6 }, () => Math.floor(Math.random() * 35) + 60);
    }

    const tasksData = Array.isArray(tasksResponse.data) ? tasksResponse.data : [];
    pendingTasks.value = tasksData.length;

    recentTasks.value = tasksData.slice(0, 4).map((task) => {
      const statusInfo = mapTaskStatus(task.status);
      const priorityInfo = mapTaskPriority(task.priority);

      let time = '刚刚';
      if (task.created_at) {
        time = new Date(task.created_at).toLocaleTimeString('zh-CN', {
          hour: '2-digit',
          minute: '2-digit'
        });
      }

      return {
        title: task.title || '未命名任务',
        time,
        ...statusInfo,
        ...priorityInfo
      };
    });

    newSuggestions.value = 2;
  } catch (error) {
    console.error('获取仪表盘数据失败:', error);
    ElMessage.error('获取首页数据失败，请稍后重试');

    todayFocusTime.value = 120;
    pendingTasks.value = 5;
    newSuggestions.value = 2;
    recentTasks.value = [
      {
        title: '完成项目文档',
        status: 'pending',
        statusText: '待处理',
        priority: 'high',
        priorityText: '高优先级',
        time: '10:30'
      },
      {
        title: '代码审查',
        status: 'in-progress',
        statusText: '进行中',
        priority: 'medium',
        priorityText: '中优先级',
        time: '09:15'
      },
      {
        title: '团队周会',
        status: 'completed',
        statusText: '已完成',
        priority: 'low',
        priorityText: '低优先级',
        time: '08:00'
      }
    ];
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  if (!userStore.isLoggedIn) {
    router.push('/login');
    return;
  }

  fetchDashboardData();
});
</script>

<style scoped>
.dashboard-page {
  --bg-card: rgba(255, 255, 255, 0.82);
  --line-soft: rgba(233, 215, 192, 0.75);
  --text-main: #2f241f;
  --text-secondary: #7b6a5f;
  --orange: #f08a4b;
  --orange-deep: #d96b2b;
  --teal: #1e8b7b;
  min-height: 100vh;
}

.hero-section {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1.3fr) minmax(320px, 0.9fr);
  gap: 28px;
  padding: 36px;
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: 32px;
  background:
    linear-gradient(135deg, rgba(255, 246, 234, 0.96), rgba(247, 252, 255, 0.92)),
    rgba(255, 255, 255, 0.85);
  box-shadow: 0 24px 60px rgba(148, 107, 73, 0.14);
  overflow: hidden;
}

.hero-section::before,
.hero-section::after {
  content: '';
  position: absolute;
  border-radius: 999px;
  filter: blur(4px);
}

.hero-section::before {
  top: -72px;
  right: -32px;
  width: 240px;
  height: 240px;
  background: rgba(242, 198, 109, 0.28);
}

.hero-section::after {
  left: -48px;
  bottom: -88px;
  width: 220px;
  height: 220px;
  background: rgba(30, 139, 123, 0.12);
}

.hero-copy,
.hero-visual {
  position: relative;
  z-index: 1;
}

.hero-badge,
.card-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 14px;
  color: var(--orange-deep);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.hero-copy h1 {
  margin: 0;
  font-size: clamp(30px, 4vw, 48px);
  line-height: 1.12;
  color: #2e2118;
}

.hero-description {
  max-width: 620px;
  margin: 18px 0 0;
  font-size: 16px;
  line-height: 1.8;
  color: var(--text-secondary);
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 28px;
}

.hero-highlights {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  margin-top: 26px;
}

.highlight-pill {
  padding: 16px 18px;
  border: 1px solid rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
  box-shadow: 0 12px 30px rgba(123, 106, 95, 0.09);
}

.dashboard-link-card {
  cursor: pointer;
}

.dashboard-link-card:focus-visible {
  outline: 3px solid rgba(217, 107, 43, 0.28);
  outline-offset: 3px;
}

.highlight-pill strong {
  display: block;
  margin-top: 8px;
  font-size: 24px;
  color: var(--text-main);
}

.highlight-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.hero-visual {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 320px;
}

.hero-image-panel {
  width: 100%;
  max-width: 460px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.95);
  border-radius: 28px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.95), rgba(255, 247, 236, 0.72));
  box-shadow: 0 18px 40px rgba(115, 90, 67, 0.16);
}

.hero-image-panel--photo {
  position: relative;
  max-width: 420px;
  padding: 14px;
  transform: rotate(-3deg);
}

.hero-image-panel--floating {
  position: absolute;
  right: -24px;
  bottom: -18px;
  max-width: 250px;
  padding: 12px;
  transform: rotate(5deg);
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.95), rgba(248, 251, 255, 0.88));
}

.hero-image {
  display: block;
  width: 100%;
  height: auto;
}

.hero-image--cover {
  height: 360px;
  object-fit: cover;
  border-radius: 20px;
}

.hero-image-badge {
  position: absolute;
  left: 28px;
  bottom: 30px;
  padding: 12px 16px;
  border-radius: 16px;
  background: rgba(20, 17, 16, 0.68);
  backdrop-filter: blur(10px);
  color: #fff;
  box-shadow: 0 12px 30px rgba(20, 17, 16, 0.22);
}

.hero-image-badge span {
  display: block;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.72);
}

.hero-image-badge strong {
  display: block;
  margin-top: 4px;
  font-size: 18px;
}

.floating-card {
  position: absolute;
  padding: 14px 18px;
  border-radius: 18px;
  background: rgba(47, 36, 31, 0.88);
  color: #fff;
  box-shadow: 0 18px 36px rgba(47, 36, 31, 0.22);
  backdrop-filter: blur(12px);
}

.floating-card span {
  display: block;
  margin-bottom: 4px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.72);
}

.floating-card strong {
  font-size: 24px;
  font-weight: 700;
}

.floating-card-top {
  top: 24px;
  right: 0;
}

.floating-card-bottom {
  bottom: 24px;
  left: 12px;
}

.overview-section,
.content-grid,
.suggestions-section,
.quick-actions {
  margin-top: 26px;
}

.overview-card,
.panel-card {
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: 24px;
  background: var(--bg-card);
  box-shadow: 0 18px 40px rgba(123, 106, 95, 0.08);
  backdrop-filter: blur(10px);
}

:deep(.el-card__body) {
  padding: 22px;
}

.overview-card {
  height: 100%;
  transition: transform 0.28s ease, box-shadow 0.28s ease;
}

.overview-card:hover,
.panel-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 24px 46px rgba(123, 106, 95, 0.14);
}

.overview-card--accent {
  cursor: pointer;
  background: linear-gradient(135deg, rgba(255, 245, 229, 0.96), rgba(255, 255, 255, 0.92));
}

.overview-item {
  display: flex;
  align-items: center;
  gap: 16px;
}

.overview-icon,
.suggestion-icon {
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 18px;
}

.overview-icon {
  width: 62px;
  height: 62px;
  font-size: 28px;
}

.attention-icon {
  background: rgba(50, 130, 246, 0.12);
  color: #3577d8;
}

.task-icon {
  background: rgba(24, 145, 127, 0.12);
  color: var(--teal);
}

.pomodoro-icon {
  background: rgba(240, 138, 75, 0.16);
  color: var(--orange);
}

.suggestion-icon {
  background: rgba(242, 198, 109, 0.18);
  color: #c78d21;
}

.overview-content h3,
.card-header h3 {
  margin: 0;
  color: var(--text-main);
}

.overview-content h3 {
  font-size: 14px;
  color: var(--text-secondary);
}

.overview-content p {
  margin: 8px 0 0;
  font-size: 24px;
  font-weight: 700;
  color: var(--text-main);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.card-header h3 {
  font-size: 24px;
}

.card-eyebrow {
  margin-bottom: 8px;
}

.attention-panel {
  display: grid;
  gap: 22px;
}

.attention-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.stat-item {
  padding: 20px;
  border: 1px solid var(--line-soft);
  border-radius: 22px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.86), rgba(255, 248, 240, 0.7));
}

.stat-label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
}

.stat-value {
  display: block;
  margin-top: 12px;
  font-size: 32px;
  color: var(--orange-deep);
}

.trend-panel {
  padding: 24px;
  border-radius: 24px;
  background: linear-gradient(180deg, rgba(244, 250, 255, 0.82), rgba(255, 250, 244, 0.88));
}

.trend-header {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 18px;
}

.trend-header h4 {
  margin: 0;
  font-size: 18px;
  color: var(--text-main);
}

.trend-header span {
  font-size: 13px;
  color: var(--text-secondary);
}

.trend-chart {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 14px;
  align-items: end;
  min-height: 220px;
}

.trend-column {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  height: 100%;
}

.trend-bar {
  width: 100%;
  max-width: 44px;
  margin-top: auto;
  border-radius: 16px 16px 8px 8px;
  background: linear-gradient(180deg, #f5c166 0%, #f08a4b 55%, #d96b2b 100%);
  box-shadow: 0 10px 18px rgba(240, 138, 75, 0.22);
  transition: transform 0.2s ease;
}

.trend-column:hover .trend-bar {
  transform: translateY(-4px);
}

.trend-column span {
  font-size: 12px;
  color: var(--text-secondary);
}

.task-list {
  display: grid;
  gap: 14px;
}

.task-item {
  padding: 18px;
  border: 1px solid rgba(236, 223, 206, 0.86);
  border-radius: 20px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.92), rgba(255, 249, 242, 0.78));
}

.task-item__main {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.task-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-main);
}

.task-time {
  font-size: 13px;
  color: var(--text-secondary);
}

.task-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 12px;
}

.task-status,
.task-priority {
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.task-status.pending {
  background: rgba(50, 130, 246, 0.12);
  color: #3577d8;
}

.task-status.in-progress {
  background: rgba(30, 139, 123, 0.12);
  color: var(--teal);
}

.task-status.completed {
  background: rgba(242, 198, 109, 0.2);
  color: #a27610;
}

.task-priority.high {
  background: rgba(230, 90, 64, 0.14);
  color: #d24f36;
}

.task-priority.medium {
  background: rgba(240, 138, 75, 0.14);
  color: var(--orange-deep);
}

.task-priority.low {
  background: rgba(30, 139, 123, 0.12);
  color: var(--teal);
}

.suggestion-item {
  display: flex;
  gap: 16px;
  height: 100%;
  padding: 22px;
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.86);
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.suggestion-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 18px 34px rgba(123, 106, 95, 0.12);
}

.suggestion-item--blue {
  background: linear-gradient(160deg, rgba(238, 247, 255, 0.92), rgba(255, 255, 255, 0.9));
}

.suggestion-item--gold {
  background: linear-gradient(160deg, rgba(255, 247, 226, 0.96), rgba(255, 255, 255, 0.9));
}

.suggestion-item--green {
  background: linear-gradient(160deg, rgba(236, 250, 246, 0.96), rgba(255, 255, 255, 0.9));
}

.suggestion-icon {
  width: 56px;
  height: 56px;
  font-size: 24px;
}

.suggestion-item h4 {
  margin: 0 0 10px;
  font-size: 18px;
  color: var(--text-main);
}

.suggestion-item p {
  margin: 0;
  line-height: 1.7;
  color: var(--text-secondary);
}

.quick-actions-shell {
  overflow: hidden;
}

.quick-actions-layout {
  display: grid;
  grid-template-columns: minmax(240px, 0.72fr) minmax(0, 1.28fr);
  gap: 24px;
  align-items: stretch;
}

.quick-actions-intro {
  padding: 10px 8px 10px 4px;
}

.quick-actions-intro h3 {
  margin: 0;
  font-size: 30px;
  line-height: 1.2;
  color: var(--text-main);
}

.quick-actions-description {
  margin: 16px 0 0;
  font-size: 15px;
  line-height: 1.8;
  color: var(--text-secondary);
}

.quick-actions-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 20px;
}

.quick-actions-tags span {
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(255, 248, 239, 0.92);
  border: 1px solid rgba(240, 219, 197, 0.9);
  color: var(--orange-deep);
  font-size: 13px;
  font-weight: 600;
}

.quick-actions-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.quick-action-tile {
  display: grid;
  grid-template-columns: 60px minmax(0, 1fr) auto;
  align-items: center;
  gap: 14px;
  width: 100%;
  padding: 18px;
  border: 1px solid rgba(236, 223, 206, 0.86);
  border-radius: 22px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.96), rgba(255, 249, 242, 0.82));
  cursor: pointer;
  text-align: left;
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}

.quick-action-tile:hover {
  transform: translateY(-4px);
  border-color: rgba(229, 179, 133, 0.95);
  box-shadow: 0 18px 34px rgba(123, 106, 95, 0.12);
}

.quick-action-tile__icon {
  width: 60px;
  height: 60px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 18px;
  font-size: 26px;
}

.quick-action-tile__icon--orange {
  background: rgba(240, 138, 75, 0.16);
  color: var(--orange-deep);
}

.quick-action-tile__icon--gold {
  background: rgba(242, 198, 109, 0.22);
  color: #b77c12;
}

.quick-action-tile__icon--blue {
  background: rgba(50, 130, 246, 0.13);
  color: #3577d8;
}

.quick-action-tile__icon--green {
  background: rgba(30, 139, 123, 0.14);
  color: var(--teal);
}

.quick-action-tile__icon--rose {
  background: rgba(222, 104, 125, 0.14);
  color: #c45469;
}

.quick-action-tile__body {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.quick-action-tile__body strong {
  font-size: 16px;
  color: var(--text-main);
}

.quick-action-tile__body span {
  font-size: 13px;
  line-height: 1.6;
  color: var(--text-secondary);
}

.quick-action-tile__meta {
  align-self: start;
  padding: 6px 10px;
  border-radius: 999px;
  background: rgba(47, 36, 31, 0.06);
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

@media (max-width: 1200px) {
  .hero-section {
    grid-template-columns: 1fr;
  }

  .hero-visual {
    min-height: auto;
  }

  .floating-card-top {
    right: 18px;
  }

  .quick-actions-layout {
    grid-template-columns: 1fr;
  }

  .hero-image-panel--floating {
    right: 16px;
    bottom: -8px;
  }
}

@media (max-width: 768px) {
  .hero-section {
    padding: 24px;
    border-radius: 24px;
  }

  .hero-highlights,
  .attention-stats {
    grid-template-columns: 1fr;
  }

  .quick-actions-grid {
    grid-template-columns: 1fr;
  }

  .quick-action-tile {
    grid-template-columns: 56px minmax(0, 1fr);
  }

  .quick-action-tile__meta {
    grid-column: 2;
    justify-self: start;
  }

  .card-header,
  .trend-header,
  .task-item__main {
    flex-direction: column;
    align-items: flex-start;
  }

  .trend-chart {
    min-height: 180px;
  }

  .floating-card {
    position: static;
    margin-top: 12px;
    width: fit-content;
  }

  .hero-visual {
    flex-direction: column;
    align-items: flex-start;
  }

  .hero-image-panel--photo,
  .hero-image-panel--floating {
    position: static;
    max-width: 100%;
    transform: none;
  }

  .hero-image-panel--floating {
    margin-top: 16px;
  }
}
</style>
