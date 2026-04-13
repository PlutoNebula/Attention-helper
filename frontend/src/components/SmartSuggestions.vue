<template>
  <div class="smart-suggestions">
    <el-card shadow="hover" class="suggestions-card">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <el-button type="text" size="small" @click="goBack">
              <i class="el-icon-back"></i> 返回主菜单
            </el-button>
            <h3>智能建议</h3>
          </div>
          <el-button type="primary" size="small" @click="refreshSuggestions">
            刷新建议
          </el-button>
        </div>
      </template>
      
      <div v-if="loading" class="loading-state">
        <el-skeleton :rows="3" animated />
      </div>
      
      <div v-else-if="error" class="error-state">
        <el-empty description="获取建议失败，请重试" />
        <el-button type="primary" @click="refreshSuggestions">重试</el-button>
      </div>
      
      <div v-else-if="!hasSuggestions" class="empty-state">
        <el-empty description="暂无建议" />
      </div>
      
      <div v-else class="suggestions-list">
        <!-- 工作流建议 -->
        <div v-if="suggestions.workflow && suggestions.workflow.length > 0" class="suggestion-section">
          <h4 class="section-title">工作流建议</h4>
          <el-collapse v-model="activeNames">
            <el-collapse-item 
              v-for="(suggestion, index) in suggestions.workflow" 
              :key="`workflow-${index}`" 
              :title="suggestion"
              :name="`workflow-${index}`"
            >
              <div class="suggestion-content">
                <div class="suggestion-actions">
                  <el-button size="small" type="primary" @click="applySuggestion('workflow', index, suggestion)">
                    应用建议
                  </el-button>
                </div>
              </div>
            </el-collapse-item>
          </el-collapse>
        </div>
        
        <!-- 休息建议 -->
        <div v-if="suggestions.breaks && suggestions.breaks.length > 0" class="suggestion-section">
          <h4 class="section-title">休息建议</h4>
          <el-collapse v-model="activeNames">
            <el-collapse-item 
              v-for="(suggestion, index) in suggestions.breaks" 
              :key="`breaks-${index}`" 
              :title="suggestion"
              :name="`breaks-${index}`"
            >
              <div class="suggestion-content">
                <div class="suggestion-actions">
                  <el-button size="small" type="primary" @click="applySuggestion('breaks', index, suggestion)">
                    应用建议
                  </el-button>
                </div>
              </div>
            </el-collapse-item>
          </el-collapse>
        </div>
        
        <!-- 优先级建议 -->
        <div v-if="suggestions.priorities && suggestions.priorities.length > 0" class="suggestion-section">
          <h4 class="section-title">优先级建议</h4>
          <el-collapse v-model="activeNames">
            <el-collapse-item 
              v-for="(suggestion, index) in suggestions.priorities" 
              :key="`priorities-${index}`" 
              :title="suggestion"
              :name="`priorities-${index}`"
            >
              <div class="suggestion-content">
                <div class="suggestion-actions">
                  <el-button size="small" type="primary" @click="applySuggestion('priorities', index, suggestion)">
                    应用建议
                  </el-button>
                </div>
              </div>
            </el-collapse-item>
          </el-collapse>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useSuggestionStore } from '../store/suggestion';

const router = useRouter();
const suggestionStore = useSuggestionStore();
const loading = ref(false);
const error = ref(false);
const activeNames = ref([]);

// 返回主菜单
const goBack = () => {
  router.push('/');
};

// 计算是否有建议
const hasSuggestions = computed(() => {
  return suggestionStore.suggestions.workflow.length > 0 ||
         suggestionStore.suggestions.breaks.length > 0 ||
         suggestionStore.suggestions.priorities.length > 0;
});

// 获取建议数据
const suggestions = computed(() => {
  return suggestionStore.suggestions;
});

// 刷新建议
const refreshSuggestions = async () => {
  loading.value = true;
  error.value = false;
  try {
    await suggestionStore.fetchSuggestions();
  } catch (err) {
    console.error('获取建议失败:', err);
    // 当API调用失败时，不设置error，而是保持使用默认的建议数据
  } finally {
    loading.value = false;
  }
};

// 应用建议
const applySuggestion = (type, index, content) => {
  console.log('应用建议:', {
    type,
    index,
    content
  });
  // 这里可以根据建议类型执行不同的操作
  // 例如，对于工作流建议，可以调整工作流程
  // 对于休息建议，可以设置休息提醒
  // 对于优先级建议，可以调整任务优先级
};

// 组件挂载时获取建议
onMounted(() => {
  refreshSuggestions();
});
</script>

<style scoped>
.smart-suggestions {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 15px;
}

.card-header h3 {
  margin: 0;
  color: #303133;
}

.loading-state,
.error-state,
.empty-state {
  padding: 40px 0;
  text-align: center;
}

.suggestions-list {
  margin-top: 20px;
}

.suggestion-section {
  margin-bottom: 30px;
}

.section-title {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
  font-weight: 600;
  border-left: 4px solid #409eff;
  padding-left: 10px;
}

.suggestion-content {
  padding: 15px 0;
}

.suggestion-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 10px;
}
</style>