<template>
  <div class="app-shell">
    <div class="app-shell__orbs">
      <span class="floating-orb floating-orb--orange orb-one"></span>
      <span class="floating-orb floating-orb--blue orb-two"></span>
      <span class="floating-orb floating-orb--green orb-three"></span>
    </div>

    <header class="app-header">
      <div class="app-header__inner page-shell">
        <div class="app-brand">
          <div class="app-brand__mark">A</div>
          <div class="app-brand__copy">
            <span class="app-brand__eyebrow">Attention OS</span>
            <h1>注意力管理助手</h1>
            <p>{{ headerSubtitle }}</p>
          </div>
        </div>

        <nav v-if="showNavigation" class="app-nav">
          <button
            v-for="item in navItems"
            :key="item.path"
            type="button"
            class="app-nav__item"
            :class="{ 'is-active': route.path === item.path }"
            @click="router.push(item.path)"
          >
            {{ item.label }}
          </button>
        </nav>

        <div class="app-actions">
          <div v-if="showUserActions" class="user-chip">
            <span class="user-chip__label">当前用户</span>
            <strong>{{ userStore.userName || '已登录用户' }}</strong>
          </div>

          <el-button
            v-if="showUserActions"
            plain
            round
            class="logout-button"
            @click="handleLogout"
          >
            退出登录
          </el-button>
        </div>
      </div>
    </header>

    <main class="app-main">
      <div class="page-shell">
        <router-view />
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { useRoute, useRouter } from 'vue-router';
import { useUserStore } from './store/user';

const route = useRoute();
const router = useRouter();
const userStore = useUserStore();

const navItems = [
  { path: '/', label: '首页' },
  { path: '/tasks', label: '任务' },
  { path: '/pomodoro', label: '番茄钟' },
  { path: '/analysis', label: '专注分析' },
  { path: '/suggestions', label: '建议' },
  { path: '/statistics', label: '统计' }
];

const showNavigation = computed(() => {
  return userStore.isLoggedIn && route.meta.requiresAuth;
});

const showUserActions = computed(() => {
  return userStore.isLoggedIn && route.meta.requiresAuth;
});

const headerSubtitle = computed(() => {
  if (route.path === '/login') {
    return '登录后即可查看任务、专注和统计数据';
  }

  if (route.path === '/register') {
    return '创建账号后开始使用专注管理功能';
  }

  return '把任务、专注节奏与数据复盘放在一个更现代的工作界面里';
});

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确认退出当前账号吗？', '退出登录', {
      type: 'warning',
      confirmButtonText: '退出',
      cancelButtonText: '取消'
    });

    userStore.logout();
    ElMessage.success('已退出登录');
    router.push('/login');
  } catch (error) {
    if (error !== 'cancel') {
      console.error('退出登录失败:', error);
      ElMessage.error('退出登录失败，请稍后重试');
    }
  }
};
</script>

<style scoped>
.app-shell {
  position: relative;
  min-height: 100vh;
}

.app-shell__orbs {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
}

.orb-one {
  top: 72px;
  left: 6%;
  width: 170px;
  height: 170px;
}

.orb-two {
  top: 120px;
  right: 8%;
  width: 240px;
  height: 240px;
}

.orb-three {
  bottom: 120px;
  left: 28%;
  width: 210px;
  height: 210px;
}

.app-header {
  position: sticky;
  top: 0;
  z-index: 20;
  padding: 18px 20px 0;
}

.app-header__inner {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  align-items: center;
  gap: 18px;
  padding: 18px 22px;
  border: 1px solid rgba(255, 255, 255, 0.94);
  border-radius: 26px;
  background: rgba(255, 255, 255, 0.72);
  box-shadow: 0 18px 44px rgba(131, 102, 76, 0.12);
  backdrop-filter: blur(18px);
}

.app-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.app-brand__mark {
  width: 52px;
  height: 52px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 18px;
  background: linear-gradient(135deg, #ee8b47, #cf5f27);
  color: #fff;
  font-size: 24px;
  font-weight: 800;
  box-shadow: 0 14px 28px rgba(207, 95, 39, 0.24);
}

.app-brand__eyebrow {
  display: block;
  color: var(--brand-deep);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.app-brand__copy h1 {
  margin: 4px 0 0;
  font-size: 24px;
  color: var(--text-main);
}

.app-brand__copy p {
  margin: 6px 0 0;
  color: var(--text-secondary);
  font-size: 13px;
}

.app-nav {
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
}

.app-nav__item {
  padding: 10px 16px;
  border: 1px solid transparent;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.64);
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.24s ease;
}

.app-nav__item:hover,
.app-nav__item.is-active {
  border-color: rgba(227, 184, 144, 0.9);
  background: rgba(255, 244, 233, 0.98);
  color: var(--brand-deep);
  box-shadow: 0 10px 22px rgba(131, 102, 76, 0.08);
}

.app-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
}

.user-chip {
  padding: 10px 14px;
  border: 1px solid rgba(240, 223, 204, 0.95);
  border-radius: 16px;
  background: rgba(255, 248, 239, 0.94);
  text-align: right;
}

.user-chip__label {
  display: block;
  color: var(--text-muted);
  font-size: 12px;
}

.user-chip strong {
  display: block;
  margin-top: 3px;
  color: var(--text-main);
}

.logout-button {
  min-width: 110px;
}

.app-main {
  position: relative;
  z-index: 1;
  padding: 24px 20px 36px;
}

@media (max-width: 1100px) {
  .app-header__inner {
    grid-template-columns: 1fr;
    justify-items: start;
  }

  .app-nav {
    justify-content: flex-start;
  }

  .app-actions {
    width: 100%;
    justify-content: flex-start;
  }
}

@media (max-width: 768px) {
  .app-header {
    padding: 14px 14px 0;
  }

  .app-main {
    padding: 18px 14px 30px;
  }

  .app-brand {
    align-items: flex-start;
  }

  .app-actions {
    flex-direction: column;
    align-items: stretch;
  }

  .user-chip {
    width: 100%;
    text-align: left;
  }
}
</style>
