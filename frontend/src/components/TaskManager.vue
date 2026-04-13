<template>
  <div class="task-manager">
    <el-card shadow="hover" class="task-card">
      <template #header>
        <div class="card-header">
          <h3>任务管理</h3>
          <el-button type="primary" @click="openAddDialog">
            <el-icon><Plus /></el-icon> 添加任务
          </el-button>
        </div>
      </template>
      
      <!-- 任务筛选 -->
      <div class="filter-section">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-select v-model="filterPriority" placeholder="筛选优先级">
              <el-option label="全部" value="all" />
              <el-option label="高" value="high" />
              <el-option label="中" value="medium" />
              <el-option label="低" value="low" />
            </el-select>
          </el-col>
          <el-col :span="12">
            <el-input v-model="searchKeyword" placeholder="搜索任务" prefix-icon="Search" />
          </el-col>
        </el-row>
      </div>
      
      <!-- 任务列表 -->
      <div class="task-list-section">
        <el-table :data="filteredTasks" stripe style="width: 100%">
          <el-table-column type="expand" width="50">
            <template #default="scope">
              <div v-if="scope.row.subtasks && scope.row.subtasks.length > 0" class="subtask-list">
                <h4>子任务</h4>
                <el-table :data="scope.row.subtasks" size="small" style="width: 100%">
                  <el-table-column prop="title" label="子任务标题" width="200" />
                  <el-table-column prop="description" label="子任务描述" />
                  <el-table-column prop="estimated_time" label="预计耗时（分钟）" width="120" />
                  <el-table-column prop="is_completed" label="状态" width="100">
                    <template #default="subScope">
                      <el-tag :type="subScope.row.is_completed ? 'success' : 'info'">
                        {{ subScope.row.is_completed ? '已完成' : '未完成' }}
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column label="操作" width="100">
                    <template #default="subScope">
                      <el-button v-if="!subScope.row.is_completed" size="small" type="success" @click="handleSubtaskComplete(subScope.row.id)">
                        完成
                      </el-button>
                      <el-tag v-else type="success">已完成</el-tag>
                    </template>
                  </el-table-column>
                </el-table>
              </div>
              <div v-else class="no-subtasks">
                暂无子任务
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="title" label="任务标题" width="300" />
          <el-table-column prop="description" label="任务描述" />
          <el-table-column prop="priority" label="优先级" width="100">
            <template #default="scope">
              <el-tag :type="getPriorityType(scope.row.priority)">
                {{ getPriorityText(scope.row.priority) }}
              </el-tag>
            </template>
          </el-table-column>
          
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)">
                {{ getStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column prop="created_at" label="创建时间" width="180">
            <template #default="scope">
              {{ formatDate(scope.row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="240" fixed="right">
            <template #default="scope">
              <el-button size="small" @click="openEditDialog(scope.row)">
                <el-icon><Edit /></el-icon> 编辑
              </el-button>
              <el-button size="small" type="danger" @click="handleDelete(scope.row.id)">
                <el-icon><Delete /></el-icon> 删除
              </el-button>
              <el-button size="small" @click="openSplitDialog(scope.row)">
                <el-icon><Grid /></el-icon> 拆分
              </el-button>
              <el-button v-if="scope.row.status !== 'completed'" size="small" type="success" @click="handleComplete(scope.row.id)">
                完成
              </el-button>
              <el-tag v-else type="success">已完成</el-tag>
            </template>
          </el-table-column>
        </el-table>
        
        <!-- 空状态 -->
        <div v-if="filteredTasks.length === 0" class="empty-state">
          <el-empty description="暂无任务" />
        </div>
      </div>
    </el-card>
    
    <!-- 添加任务对话框 -->
    <el-dialog
      v-model="addDialogVisible"
      title="添加任务"
      width="500px"
    >
      <el-form :model="addForm" label-width="100px">
        <el-form-item label="任务标题" required>
          <el-input v-model="addForm.title" placeholder="请输入任务标题" />
        </el-form-item>
        <el-form-item label="任务描述">
          <el-input
            v-model="addForm.description"
            type="textarea"
            placeholder="请输入任务描述"
            :rows="3"
          />
        </el-form-item>
        <el-form-item label="优先级" required>
          <el-select v-model="addForm.priority" placeholder="请选择优先级">
            <el-option label="高" value="high" />
            <el-option label="中" value="medium" />
            <el-option label="低" value="low" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="addDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="addTask">添加</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 编辑任务对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑任务"
      width="500px"
    >
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="任务标题" required>
          <el-input v-model="editForm.title" placeholder="请输入任务标题" />
        </el-form-item>
        <el-form-item label="任务描述">
          <el-input
            v-model="editForm.description"
            type="textarea"
            placeholder="请输入任务描述"
            :rows="3"
          />
        </el-form-item>
        <el-form-item label="优先级" required>
          <el-select v-model="editForm.priority" placeholder="请选择优先级">
            <el-option label="高" value="high" />
            <el-option label="中" value="medium" />
            <el-option label="低" value="low" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="editForm.status" placeholder="请选择状态">
            <el-option label="未完成" value="pending" />
            <el-option label="已完成" value="completed" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="editDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="updateTask">更新</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { Plus, Edit, Delete, Grid, Search } from '@element-plus/icons-vue';
import { useTaskStore } from '../store/task';
import api from '../services/api';

const taskStore = useTaskStore();

// 对话框状态
const addDialogVisible = ref(false);
const editDialogVisible = ref(false);

// 筛选条件
const filterPriority = ref('all');
const searchKeyword = ref('');

// 表单数据
const addForm = ref({
  title: '',
  description: '',
  priority: 'medium'
});

const editForm = ref({
  id: '',
  title: '',
  description: '',
  priority: 'medium',
  status: 'pending'
});

// 计算属性：筛选后的任务列表
const filteredTasks = computed(() => {
  let tasks = taskStore.getTasks;
  
  // 优先级筛选
  if (filterPriority.value !== 'all') {
    tasks = tasks.filter(task => task.priority === filterPriority.value);
  }
  
  // 关键词搜索
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase();
    tasks = tasks.filter(task => 
      task.title.toLowerCase().includes(keyword) ||
      task.description.toLowerCase().includes(keyword)
    );
  }
  
  return tasks;
});

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  });
};

// 获取优先级类型
const getPriorityType = (priority) => {
  switch (priority) {
    case 'high': return 'danger';
    case 'medium': return 'warning';
    case 'low': return 'success';
    default: return 'info';
  }
};

// 获取优先级文本
const getPriorityText = (priority) => {
  switch (priority) {
    case 'high': return '高';
    case 'medium': return '中';
    case 'low': return '低';
    default: return '未知';
  }
};

// 获取状态类型
const getStatusType = (status) => {
  switch (status) {
    case 'completed': return 'success';
    case 'in_progress': return 'warning';
    case 'pending': return 'info';
    default: return 'info';
  }
};

// 获取状态文本
const getStatusText = (status) => {
  switch (status) {
    case 'completed': return '已完成';
    case 'in_progress': return '进行中';
    case 'pending': return '待处理';
    default: return '未知';
  }
};

// 打开添加任务对话框
const openAddDialog = () => {
  addForm.value = {
    title: '',
    description: '',
    priority: 'medium'
  };
  addDialogVisible.value = true;
};

// 打开编辑任务对话框
const openEditDialog = (task) => {
  editForm.value = {
    id: task.id,
    title: task.title,
    description: task.description,
    priority: task.priority,
    status: task.status
  };
  editDialogVisible.value = true;
};

// 打开任务拆分对话框
const openSplitDialog = (task) => {
  // 跳转到任务页面的任务拆分标签页
  window.location.href = '/tasks#task-splitter';
  // 这里可以添加逻辑将任务ID传递给TaskSplitter组件
  console.log('拆分任务:', task);
};

// 添加任务
const addTask = async () => {
  try {
    const response = await api.post('/tasks', {
      title: addForm.value.title,
      description: addForm.value.description,
      priority: addForm.value.priority
    });
    
    addDialogVisible.value = false;
    await taskStore.fetchTasks();
    console.log('任务添加成功:', response.data);
  } catch (error) {
    console.error('添加任务失败:', error);
  }
};

// 更新任务
const updateTask = async () => {
  try {
    const response = await api.put(`/tasks/${editForm.value.id}`, {
      title: editForm.value.title,
      description: editForm.value.description,
      priority: editForm.value.priority,
      status: editForm.value.status
    });
    
    editDialogVisible.value = false;
    await taskStore.fetchTasks();
    console.log('任务更新成功:', response.data);
  } catch (error) {
    console.error('更新任务失败:', error);
  }
};

// 删除任务
const handleDelete = async (taskId) => {
  try {
    await api.delete(`/tasks/${taskId}`);
    await taskStore.fetchTasks();
    console.log('任务删除成功');
  } catch (error) {
    console.error('删除任务失败:', error);
  }
};

// 完成任务
const handleComplete = async (taskId) => {
  try {
    // 首先将主任务标记为完成
    await api.put(`/tasks/${taskId}`, {
      status: 'completed'
    });
    
    // 刷新任务列表以获取最新数据
    await taskStore.fetchTasks();
    console.log('任务完成成功');
    
    // 查找该主任务
    const tasks = taskStore.getTasks;
    const targetTask = tasks.find(task => task.id === taskId);
    
    // 如果主任务有子任务，将所有子任务标记为完成
    if (targetTask && targetTask.subtasks && targetTask.subtasks.length > 0) {
      // 过滤出未完成的子任务
      const incompleteSubtasks = targetTask.subtasks.filter(subtask => !subtask.is_completed);
      
      // 逐个将子任务标记为完成
      for (const subtask of incompleteSubtasks) {
        try {
          await api.put(`/tasks/subtasks/${subtask.id}/status`, {
            is_completed: true
          });
          console.log(`子任务 ${subtask.id} 已完成`);
        } catch (subtaskError) {
          console.error(`完成子任务 ${subtask.id} 失败:`, subtaskError);
        }
      }
      
      // 再次刷新任务列表
      if (incompleteSubtasks.length > 0) {
        await taskStore.fetchTasks();
        console.log('所有子任务已自动标记为完成');
      }
    }
  } catch (error) {
    console.error('完成任务失败:', error);
  }
};

// 完成子任务
const handleSubtaskComplete = async (subtaskId) => {
  try {
    await api.put(`/tasks/subtasks/${subtaskId}/status`, {
      is_completed: true
    });
    
    // 刷新任务列表
    await taskStore.fetchTasks();
    console.log('子任务完成成功');
    
    // 查找包含该子任务的主任务
    const tasks = taskStore.getTasks;
    let targetTask = null;
    
    for (const task of tasks) {
      if (task.subtasks && task.subtasks.some(subtask => subtask.id === subtaskId)) {
        targetTask = task;
        break;
      }
    }
    
    // 检查主任务的所有子任务是否都已完成
    if (targetTask && targetTask.subtasks) {
      const allSubtasksCompleted = targetTask.subtasks.every(subtask => subtask.is_completed);
      
      // 如果所有子任务都已完成，将主任务标记为完成
      if (allSubtasksCompleted && targetTask.status !== 'completed') {
        await api.put(`/tasks/${targetTask.id}`, {
          status: 'completed'
        });
        // 再次刷新任务列表
        await taskStore.fetchTasks();
        console.log('主任务已自动标记为完成');
      }
    }
  } catch (error) {
    console.error('完成子任务失败:', error);
  }
};





// 组件挂载时获取任务列表
onMounted(() => {
  taskStore.fetchTasks();
});
</script>

<style scoped>
.task-manager {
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

.filter-section {
  margin: 20px 0;
}

.task-list-section {
  margin-top: 20px;
}

.empty-state {
  margin: 40px 0;
  text-align: center;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
}

.subtask-list {
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 8px;
  margin: 10px 0;
}

.subtask-list h4 {
  margin: 0 0 15px 0;
  color: #303133;
}

.no-subtasks {
  padding: 15px;
  color: #909399;
  text-align: center;
}
</style>
