import { defineStore } from "pinia";

export const usePomodoroStore = defineStore("pomodoro", {
  state: () => ({
    // 番茄钟状态: idle, running, paused
    status: 'idle',
    // 当前阶段: work, shortBreak, longBreak
    currentPhase: 'work',
    // 计时器设置（分钟）
    settings: {
      work: 25,
      shortBreak: 5,
      longBreak: 15
    },
    // 轮次计数
    roundCount: 0,
    // 总轮次目标
    totalRounds: 4,
    // 剩余时间（秒）
    remainingTime: 25 * 60,
    // 历史记录
    history: []
  }),
  
  getters: {
    // 格式化剩余时间
    formattedTime: (state) => {
      const minutes = Math.floor(state.remainingTime / 60);
      const seconds = state.remainingTime % 60;
      return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    },
    // 当前阶段的总时间（秒）
    currentPhaseTime: (state) => {
      return state.settings[state.currentPhase] * 60;
    },
    // 完成的轮次百分比
    progressPercentage: (state) => {
      return (state.roundCount / state.totalRounds) * 100;
    }
  },
  
  actions: {
    // 开始番茄钟
    start() {
      this.status = 'running';
    },
    
    // 暂停番茄钟
    pause() {
      this.status = 'paused';
    },
    
    // 停止番茄钟
    stop() {
      this.status = 'idle';
      this.remainingTime = this.settings[this.currentPhase] * 60;
    },
    
    // 重置番茄钟
    reset() {
      this.status = 'idle';
      this.currentPhase = 'work';
      this.roundCount = 0;
      this.remainingTime = this.settings.work * 60;
    },
    
    // 减少剩余时间
    decreaseTime() {
      if (this.status === 'running' && this.remainingTime > 0) {
        this.remainingTime--;
      }
    },
    
    // 切换到下一个阶段
    nextPhase() {
      if (this.currentPhase === 'work') {
        this.roundCount++;
        // 每4个工作轮次后进行长休息
        if (this.roundCount % this.totalRounds === 0) {
          this.currentPhase = 'longBreak';
        } else {
          this.currentPhase = 'shortBreak';
        }
      } else {
        // 休息结束后回到工作阶段
        this.currentPhase = 'work';
      }
      
      // 重置当前阶段的时间
      this.remainingTime = this.settings[this.currentPhase] * 60;
    },
    
    // 更新设置
    updateSettings(newSettings) {
      this.settings = { ...this.settings, ...newSettings };
      // 如果当前是空闲状态，重置剩余时间
      if (this.status === 'idle') {
        this.remainingTime = this.settings[this.currentPhase] * 60;
      }
    },
    
    // 记录番茄钟数据
    addToHistory() {
      if (this.currentPhase === 'work' && this.roundCount > 0) {
        this.history.push({
          type: 'work',
          duration: this.settings.work,
          timestamp: new Date().toISOString()
        });
      }
    }
  }
});
