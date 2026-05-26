<template>
  <span class="icon" :style="{ fontSize: size + 'px' }">
    <slot />
  </span>
</template>

<script setup>
defineProps({
  size: { type: Number, default: 16 },
});
</script>

<style scoped>
.icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
}
</style>
