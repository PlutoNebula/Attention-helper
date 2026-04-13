<template>
  <div class="task-splitter">
    <el-card shadow="hover" class="splitter-card">
      <template #header>
        <div class="card-header">
          <h3>任务拆分</h3>
        </div>
      </template>
      
      <!-- 任务拆分表单 -->
      <el-form :model="splitForm" label-width="100px">
        <el-form-item label="选择任务" required>
          <el-select v-model="splitForm.task_id" placeholder="请选择要拆分的任务" @change="loadTaskDescription">
            <el-option
              v-for="task in tasks"
              :key="task.id"
              :label="task.title"
              :value="task.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="任务描述">
          <el-input
            v-model="splitForm.description"
            type="textarea"
            placeholder="若传入则优先使用该描述进行拆分；若不传，则使用原任务的描述，若仍为空则使用原任务标题"
            :rows="3"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="splitTask" :loading="loading">
            拆分任务
          </el-button>
          <el-button @click="resetForm">
            重置
          </el-button>
        </el-form-item>
      </el-form>
      
      <!-- 拆分结果 -->
      <div v-if="splitResult" class="split-result">
        <el-divider content-position="left">拆分结果</el-divider>
        <el-table :data="splitResult.subtasks" style="width: 100%">
          <el-table-column prop="title" label="子任务标题" />
          <el-table-column prop="description" label="子任务描述" />
          <el-table-column prop="estimated_time" label="预计耗时（分钟）" />
          <el-table-column prop="status" label="状态" />
        </el-table>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useTaskStore } from '../store/task';
import api from '../services/api';
import { ElMessage } from 'element-plus';

const taskStore = useTaskStore();
const loading = ref(false);
const tasks = ref([]);
const splitResult = ref(null);

// 拆分表单
const splitForm = ref({
  task_id: '',
  description: ''
});

// 重置表单
const resetForm = () => {
  splitForm.value = {
    task_id: '',
    description: ''
  };
  splitResult.value = null;
};

// 加载任务描述
const loadTaskDescription = async (taskId) => {
  try {
    // 从任务列表中查找任务
    const selectedTask = tasks.value.find(task => task.id === taskId);
    if (selectedTask) {
      // 使用任务的描述或标题作为默认描述
      splitForm.value.description = selectedTask.description || selectedTask.title;
    }
  } catch (error) {
    console.error('加载任务描述失败:', error);
  }
};

// 拆分任务
const splitTask = async () => {
  if (!splitForm.value.task_id) {
    ElMessage.warning('请选择要拆分的任务');
    return;
  }
  
  try {
    loading.value = true;
    
    const response = await api.post('/tasks/split', {
      task_id: splitForm.value.task_id,
      description: splitForm.value.description
    });
    
    console.log('任务拆分成功:', response.data);
    splitResult.value = response.data;
    ElMessage.success('任务拆分成功');
    // 刷新任务列表
    await taskStore.fetchTasks();
  } catch (error) {
    console.error('拆分任务失败:', error);
    ElMessage.error('任务拆分失败，请重试');
  } finally {
    loading.value = false;
  }
};

// 组件挂载时获取任务列表
onMounted(async () => {
  await taskStore.fetchTasks();
  tasks.value = taskStore.getTasks;
});
</script>

<style scoped>
.task-splitter {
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

.subtask-item {
  margin-bottom: 20px;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 8px;
}

.subtask-item:last-child {
  margin-bottom: 0;
}
</style>
