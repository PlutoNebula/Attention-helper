<template>
  <div class="auth-shell">
    <el-card class="auth-card glass-card" shadow="hover">
      <template #header>
        <div class="auth-header">
          <span class="page-hero__eyebrow">Welcome Back</span>
          <h2 class="auth-title">登录账号</h2>
          <p class="auth-subtitle">
            进入你的专注工作台，继续管理任务节奏、番茄钟与每日统计。
          </p>
        </div>
      </template>

      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="rules"
        label-position="top"
        class="auth-form"
      >
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="loginForm.email" placeholder="请输入邮箱" type="email" />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="loginForm.password"
            placeholder="请输入密码"
            type="password"
            show-password
          />
        </el-form-item>

        <div class="auth-actions">
          <el-button type="primary" @click="handleLogin" :loading="loading" class="auth-primary">
            登录
          </el-button>
          <el-button @click="$router.push('/register')" class="auth-secondary">
            没有账号，去注册
          </el-button>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import api from '../services/api';
import { useUserStore } from '../store/user';

const router = useRouter();
const userStore = useUserStore();
const loginFormRef = ref(null);
const loading = ref(false);

const loginForm = reactive({
  email: '',
  password: ''
});

const rules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' }
  ]
};

const handleLogin = async () => {
  try {
    await loginFormRef.value.validate();
    loading.value = true;

    const response = await api.post('/auth/login', {
      email: loginForm.email,
      password: loginForm.password
    });

    userStore.setUser(response.data.user);
    userStore.setToken(response.data.access_token);
    ElMessage.success('登录成功');
    router.push('/');
  } catch (error) {
    console.error('登录失败:', error);
    if (error.response) {
      ElMessage.error(error.response.data.detail || '登录失败，请检查邮箱和密码');
    } else {
      ElMessage.error('网络错误，请稍后重试');
    }
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
.auth-header {
  text-align: left;
}

.auth-form {
  padding-bottom: 12px;
}

.auth-primary,
.auth-secondary {
  width: 100%;
  margin-left: 0 !important;
}
</style>
