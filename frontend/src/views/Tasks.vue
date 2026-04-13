<template>
  <div class="tasks-page section-stack">
    <section class="page-hero page-hero--image tasks-hero">
      <div class="page-hero__overlay"></div>
      <div class="page-hero__inner tasks-hero__inner">
        <div>
          <span class="page-hero__eyebrow">Task Studio</span>
          <h2 class="page-hero__title">任务管理与拆分工作台</h2>
          <p class="page-hero__description">
            在一个界面里完成任务浏览、编辑、优先级管理和拆分规划，让复杂工作变成清晰的行动列表。
          </p>
          <div class="page-hero__stats">
            <span class="page-hero__stat">当前标签：<strong>{{ activeTabLabel }}</strong></span>
            <span class="page-hero__stat">已加载任务：<strong>{{ taskStore.getTasks.length }}</strong></span>
          </div>
        </div>
      </div>
    </section>

    <el-card shadow="hover" class="glass-card tasks-card">
      <el-tabs v-model="activeTab" class="tasks-tabs">
        <el-tab-pane label="任务列表" name="task-manager">
          <TaskManager />
        </el-tab-pane>
        <el-tab-pane label="任务拆分" name="task-splitter">
          <TaskSplitter />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import TaskManager from '../components/TaskManager.vue';
import TaskSplitter from '../components/TaskSplitter.vue';
import tasksHeroImage from '../assets/photos/tasks-setup.jpg';
import { useTaskStore } from '../store/task';

const taskStore = useTaskStore();
const activeTab = ref('task-manager');

const activeTabLabel = computed(() => {
  return activeTab.value === 'task-splitter' ? '任务拆分' : '任务列表';
});

const checkHash = () => {
  const hash = window.location.hash.substring(1);
  if (hash === 'task-splitter') {
    activeTab.value = 'task-splitter';
  } else {
    activeTab.value = 'task-manager';
  }
};

watch(activeTab, (newTab) => {
  window.location.hash = newTab;
});

onMounted(() => {
  document.documentElement.style.setProperty('--tasks-hero-image', `url("${tasksHeroImage}")`);
  taskStore.fetchTasks();
  checkHash();
  window.addEventListener('hashchange', checkHash);
});

onUnmounted(() => {
  window.removeEventListener('hashchange', checkHash);
});
</script>

<style scoped>
.tasks-tabs {
  padding: 4px 2px;
}

.tasks-hero {
  background-image:
    linear-gradient(120deg, rgba(31, 22, 19, 0.7), rgba(31, 22, 19, 0.28)),
    var(--tasks-hero-image);
  background-size: cover;
  background-position: center;
}

.tasks-hero__inner {
  position: relative;
  z-index: 2;
}

.tasks-hero :deep(.page-hero__eyebrow),
.tasks-hero :deep(.page-hero__title),
.tasks-hero :deep(.page-hero__description),
.tasks-hero :deep(.page-hero__stat) {
  color: #fff;
}

.tasks-hero :deep(.page-hero__stat) {
  background: rgba(255, 255, 255, 0.14);
  border-color: rgba(255, 255, 255, 0.24);
}
</style>
