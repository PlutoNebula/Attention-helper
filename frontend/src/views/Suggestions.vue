<template>
  <div class="suggestions-page section-stack">
    <section class="page-hero">
      <div class="page-hero__inner">
        <div>
          <span class="page-hero__eyebrow">Smart Advice</span>
          <h2 class="page-hero__title">让建议不只是提示，而是行动线索</h2>
          <p class="page-hero__description">
            工作流、休息节奏和优先级建议会集中展示在这里，帮助你更快做出下一步决策。
          </p>
          <div class="page-hero__stats">
            <span class="page-hero__stat">涵盖工作流、休息与优先级</span>
          </div>
        </div>
      </div>
    </section>

    <SmartSuggestions />
  </div>
</template>

<script setup>
import { onMounted } from 'vue';
import SmartSuggestions from '../components/SmartSuggestions.vue';
import { useSuggestionStore } from '../store/suggestion';

const suggestionStore = useSuggestionStore();

onMounted(() => {
  suggestionStore.fetchSuggestions();
});
</script>

<style scoped>
</style>
