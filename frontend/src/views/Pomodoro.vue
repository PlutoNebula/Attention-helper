<template>
  <div class="pomodoro-page section-stack">
    <section class="page-hero page-hero--image pomodoro-hero">
      <div class="page-hero__inner pomodoro-hero__inner">
        <div>
          <span class="page-hero__eyebrow">Pomodoro Flow</span>
          <h2 class="page-hero__title">让专注节奏更有仪式感</h2>
          <p class="page-hero__description">
            用更现代的番茄钟界面切换工作与休息，把节奏感和反馈感拉满，帮助你稳定进入专注状态。
          </p>
          <div class="page-hero__stats">
            <span class="page-hero__stat">工作时长可自定义</span>
            <span class="page-hero__stat">支持轮次与休息节奏管理</span>
          </div>
        </div>
      </div>
    </section>

    <el-card shadow="hover" class="glass-card pomodoro-card">
      <PomodoroTimer />
    </el-card>
  </div>
</template>

<script setup>
import { onMounted } from 'vue';
import pomodoroHeroImage from '../assets/photos/pomodoro-clock.jpg';
import PomodoroTimer from '../components/PomodoroTimer.vue';

onMounted(() => {
  document.documentElement.style.setProperty('--pomodoro-hero-image', `url("${pomodoroHeroImage}")`);
});
</script>

<style scoped>
.pomodoro-card {
  padding: 8px;
}

.pomodoro-hero {
  background-image:
    linear-gradient(120deg, rgba(42, 22, 18, 0.72), rgba(42, 22, 18, 0.24)),
    var(--pomodoro-hero-image);
  background-size: cover;
  background-position: center;
}

.pomodoro-hero__inner {
  position: relative;
  z-index: 2;
}

.pomodoro-hero :deep(.page-hero__eyebrow),
.pomodoro-hero :deep(.page-hero__title),
.pomodoro-hero :deep(.page-hero__description),
.pomodoro-hero :deep(.page-hero__stat) {
  color: #fff;
}

.pomodoro-hero :deep(.page-hero__stat) {
  background: rgba(255, 255, 255, 0.14);
  border-color: rgba(255, 255, 255, 0.24);
}
</style>
