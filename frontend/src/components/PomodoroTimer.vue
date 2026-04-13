<template>
  <div class="pomodoro-timer">
    <!-- 阶段显示 -->
    <div class="phase-indicator">
      <h2>{{ phaseTitle }}</h2>
      <p>{{ phaseDescription }}</p>
    </div>
    
    <!-- 计时器显示 -->
    <div class="timer-container">
      <div class="timer-circle">
        <svg width="250" height="250" class="timer-svg">
          <circle 
            cx="125" 
            cy="125" 
            r="110" 
            fill="none" 
            stroke="#e0e0e0" 
            stroke-width="8"
          />
          <circle 
            cx="125" 
            cy="125" 
            r="110" 
            fill="none" 
            :stroke="phaseColor" 
            stroke-width="8"
            :stroke-dasharray="circumference"
            :stroke-dashoffset="strokeDashoffset"
            stroke-linecap="round"
            transform="rotate(-90 125 125)"
            class="timer-progress"
          />
        </svg>
        <div class="timer-display">
          <span class="time">{{ pomodoroStore.formattedTime }}</span>
        </div>
      </div>
    </div>
    
    <!-- 控制按钮 -->
    <div class="controls">
      <el-button 
        v-if="pomodoroStore.status === 'idle' || pomodoroStore.status === 'paused'" 
        type="primary" 
        size="large" 
        @click="startTimer"
        class="control-button"
      >
        开始
      </el-button>
      <el-button 
        v-else-if="pomodoroStore.status === 'running'" 
        type="warning" 
        size="large" 
        @click="pauseTimer"
        class="control-button"
      >
        暂停
      </el-button>
      <el-button 
        type="danger" 
        size="large" 
        @click="stopTimer"
        class="control-button"
      >
        停止
      </el-button>
      <el-button 
        type="info" 
        size="large" 
        @click="skipPhase"
        class="control-button"
      >
        跳过
      </el-button>
    </div>
    
    <!-- 轮次进度 -->
    <div class="round-progress">
      <div class="progress-info">
        <span>轮次: {{ pomodoroStore.roundCount }}/{{ pomodoroStore.totalRounds }}</span>
      </div>
      <el-progress 
        :percentage="pomodoroStore.progressPercentage" 
        :stroke-width="10" 
        :color="phaseColor"
      />
    </div>
    
    <!-- 设置面板 -->
    <div class="settings-panel">
      <h3>设置</h3>
      <el-form :inline="true" class="settings-form">
        <el-form-item label="工作时长">
          <el-input-number 
            v-model="settings.work" 
            :min="1" 
            :max="60" 
            @change="updateSettings"
          />
          <span class="unit">分钟</span>
        </el-form-item>
        <el-form-item label="短休时长">
          <el-input-number 
            v-model="settings.shortBreak" 
            :min="1" 
            :max="30" 
            @change="updateSettings"
          />
          <span class="unit">分钟</span>
        </el-form-item>
        <el-form-item label="长休时长">
          <el-input-number 
            v-model="settings.longBreak" 
            :min="1" 
            :max="60" 
            @change="updateSettings"
          />
          <span class="unit">分钟</span>
        </el-form-item>
        <el-form-item label="总轮次">
          <el-input-number 
            v-model="pomodoroStore.totalRounds" 
            :min="1" 
            :max="10" 
          />
        </el-form-item>
      </el-form>
    </div>
    
    <!-- 历史记录 -->
    <div class="history-panel">
      <h3>今日记录</h3>
      <div class="history-list">
        <el-empty v-if="todayHistory.length === 0" description="暂无记录" />
        <el-timeline v-else>
          <el-timeline-item 
            v-for="(item, index) in todayHistory" 
            :key="index"
            :timestamp="formatTime(item.timestamp)"
            type="success"
            placement="top"
          >
            完成 {{ item.duration }} 分钟工作
          </el-timeline-item>
        </el-timeline>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { usePomodoroStore } from '../store/pomodoro';
import { ElMessage } from 'element-plus';
import api from '../services/api';

const pomodoroStore = usePomodoroStore();
const settings = ref({ ...pomodoroStore.settings });
let timerInterval = null;

// 计算圆形进度条相关
const circumference = 2 * Math.PI * 110;
const strokeDashoffset = computed(() => {
  const progress = pomodoroStore.remainingTime / pomodoroStore.currentPhaseTime;
  return circumference * (1 - progress);
});

// 阶段标题和描述
const phaseTitle = computed(() => {
  switch (pomodoroStore.currentPhase) {
    case 'work': return '工作时间';
    case 'shortBreak': return '短休息';
    case 'longBreak': return '长休息';
    default: return '工作时间';
  }
});

const phaseDescription = computed(() => {
  switch (pomodoroStore.currentPhase) {
    case 'work': return '保持专注，加油！';
    case 'shortBreak': return '短暂休息，放松一下';
    case 'longBreak': return '长时间休息，恢复精力';
    default: return '';
  }
});

// 阶段颜色
const phaseColor = computed(() => {
  switch (pomodoroStore.currentPhase) {
    case 'work': return '#1890ff';
    case 'shortBreak': return '#389e0d';
    case 'longBreak': return '#d48806';
    default: return '#1890ff';
  }
});

// 今日历史记录
const todayHistory = computed(() => {
  const today = new Date().toDateString();
  return pomodoroStore.history.filter(item => {
    const itemDate = new Date(item.timestamp).toDateString();
    return itemDate === today;
  });
});

// 开始计时器
const startTimer = () => {
  pomodoroStore.start();
  if (!timerInterval) {
    timerInterval = setInterval(() => {
      pomodoroStore.decreaseTime();
      // 时间到，切换到下一个阶段
      if (pomodoroStore.remainingTime === 0) {
        handleTimerComplete();
      }
    }, 1000);
  }
};

// 暂停计时器
const pauseTimer = () => {
  pomodoroStore.pause();
  if (timerInterval) {
    clearInterval(timerInterval);
    timerInterval = null;
  }
};

// 停止计时器
const stopTimer = () => {
  pomodoroStore.stop();
  if (timerInterval) {
    clearInterval(timerInterval);
    timerInterval = null;
  }
};

// 跳过当前阶段
const skipPhase = async () => {
  // 如果是工作阶段，记录到历史和后端
  if (pomodoroStore.currentPhase === 'work') {
    // 记录到本地历史
    pomodoroStore.addToHistory();
    
    // 记录到后端
    try {
      await api.post('/pomodoro', {
        duration: pomodoroStore.settings.work,
        type: 'work',
        completed: false
      });
    } catch (error) {
      console.error('记录番茄钟数据失败:', error);
      ElMessage.error('记录番茄钟数据失败，请稍后重试');
    }
  }
  
  pomodoroStore.nextPhase();
};

// 处理计时器完成
const handleTimerComplete = async () => {
  if (timerInterval) {
    clearInterval(timerInterval);
    timerInterval = null;
  }
  
  // 播放提示音
  playNotificationSound();
  
  // 显示通知
    ElMessage({
      message: `${phaseTitle.value}结束！`,
      type: 'success',
      duration: 3000
    });
    
    // 如果是工作阶段，记录到历史和后端
    if (pomodoroStore.currentPhase === 'work') {
      // 记录到本地历史
      pomodoroStore.addToHistory();
      
      // 记录到后端
    try {
      await api.post('/pomodoro', {
        duration: pomodoroStore.settings.work,
        type: 'work',
        completed: true
      });
    } catch (error) {
      console.error('记录番茄钟数据失败:', error);
      ElMessage.error('记录番茄钟数据失败，请稍后重试');
    }
  }
  
  // 切换到下一个阶段
  pomodoroStore.nextPhase();
  
  // 自动开始下一个阶段
  startTimer();
};

// 播放通知声音
const playNotificationSound = () => {
  // 这里可以添加通知声音逻辑
};

// 更新设置
const updateSettings = () => {
  // 更新本地设置
  pomodoroStore.updateSettings(settings.value);
  ElMessage.success('设置更新成功');
};

// 格式化时间
const formatTime = (timestamp) => {
  const date = new Date(timestamp);
  return date.toLocaleTimeString('zh-CN', { 
    hour: '2-digit', 
    minute: '2-digit' 
  });
};

// 组件挂载时初始化
onMounted(() => {
  // 初始化设置
  settings.value = { ...pomodoroStore.settings };
});

// 组件卸载时清理
onUnmounted(() => {
  if (timerInterval) {
    clearInterval(timerInterval);
  }
});
</script>

<style scoped>
.pomodoro-timer {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 10px;
}

.phase-indicator {
  text-align: center;
  margin-bottom: 30px;
}

.phase-indicator h2 {
  margin: 0 0 10px 0;
  color: #1a1a1a;
  font-weight: bold;
}

.phase-indicator p {
  margin: 0;
  color: #404040;
  font-size: 16px;
  font-weight: 500;
}

.timer-container {
  display: flex;
  justify-content: center;
  margin-bottom: 40px;
}

.timer-circle {
  position: relative;
  width: 250px;
  height: 250px;
}

.timer-svg {
  transform: rotate(-90deg);
}

.timer-progress {
  transition: stroke-dashoffset 1s linear;
}

.timer-display {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.time {
  font-size: 48px;
  font-weight: bold;
  color: #303133;
}

.controls {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-bottom: 40px;
}

.control-button {
  min-width: 100px;
}

.round-progress {
  margin-bottom: 40px;
}

.progress-info {
  margin-bottom: 10px;
  text-align: center;
  font-size: 14px;
  color: #606266;
}

.settings-panel {
  margin-bottom: 40px;
  padding: 20px;
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.settings-panel h3 {
  margin: 0 0 20px 0;
  color: #303133;
}

.settings-form {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  align-items: center;
}

.unit {
  margin-left: 5px;
  color: #606266;
}

.history-panel {
  padding: 20px;
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.history-panel h3 {
  margin: 0 0 20px 0;
  color: #303133;
}

.history-list {
  max-height: 200px;
  overflow-y: auto;
}
</style>