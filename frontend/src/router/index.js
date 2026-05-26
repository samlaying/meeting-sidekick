import { createRouter, createWebHistory } from 'vue-router';
import MeetingView from '@/components/templates/MeetingView.vue';
import HistoryView from '@/components/templates/HistoryView.vue';

const routes = [
  { path: '/', component: MeetingView },
  { path: '/history', component: HistoryView },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
