<template>
  <div class="auth-shell">
    <el-card class="auth-card glass-card" shadow="hover">
      <template #header>
        <div class="auth-header">
          <span class="page-hero__eyebrow">Create Account</span>
          <h2 class="auth-title">创建账号</h2>
          <p class="auth-subtitle">
            注册后即可开启你的专注工作流，把任务、专注和复盘整合到一个界面里。
          </p>
        </div>
      </template>

      <el-form
        ref="registerFormRef"
        :model="registerForm"
        :rules="rules"
        label-position="top"
        class="auth-form"
      >
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="registerForm.email" placeholder="请输入邮箱" type="email" />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="registerForm.password"
            placeholder="请输入密码"
            type="password"
            show-password
          />
        </el-form-item>

        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="registerForm.confirmPassword"
            placeholder="请再次输入密码"
            type="password"
            show-password
          />
        </el-form-item>

        <el-form-item label="用户名" prop="name">
          <el-input v-model="registerForm.name" placeholder="请输入用户名" />
        </el-form-item>

        <div class="auth-actions">
          <el-button type="primary" @click="handleRegister" :loading="loading" class="auth-primary">
            注册
          </el-button>
          <el-button @click="$router.push('/login')" class="auth-secondary">
            已有账号，去登录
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

const router = useRouter();
const registerFormRef = ref(null);
const loading = ref(false);

const registerForm = reactive({
  email: '',
  password: '',
  confirmPassword: '',
  name: ''
});

const rules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== registerForm.password) {
          callback(new Error('两次输入的密码不一致'));
          return;
        }

        callback();
      },
      trigger: 'blur'
    }
  ],
  name: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, message: '用户名长度不能少于 2 个字符', trigger: 'blur' }
  ]
};

const handleRegister = async () => {
  try {
    await registerFormRef.value.validate();
    loading.value = true;

    await api.post('/auth/register', {
      email: registerForm.email,
      password: registerForm.password,
      name: registerForm.name
    });

    ElMessage.success('注册成功，请登录');
    router.push('/login');
  } catch (error) {
    console.error('注册失败:', error);
    if (error.response) {
      ElMessage.error(error.response.data.detail || '注册失败，请稍后重试');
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
