import { createRouter, createWebHistory } from "vue-router";

const routes = [
  { path: "/", name: "dashboard", component: () => import("../views/Dashboard.vue"), meta: { requiresAuth: true } },
  { path: "/tasks", name: "tasks", component: () => import("../views/Tasks.vue"), meta: { requiresAuth: true } },
  { path: "/analysis", name: "analysis", component: () => import("../components/AttentionDashboard.vue"), meta: { requiresAuth: true } },
  { path: "/suggestions", name: "suggestions", component: () => import("../views/Suggestions.vue"), meta: { requiresAuth: true } },
  { path: "/pomodoro", name: "pomodoro", component: () => import("../views/Pomodoro.vue"), meta: { requiresAuth: true } },
  { path: "/statistics", name: "statistics", component: () => import("../views/Statistics.vue"), meta: { requiresAuth: true } },
  { path: "/login", name: "login", component: () => import("../views/Login.vue"), meta: { requiresAuth: false } },
  { path: "/register", name: "register", component: () => import("../views/Register.vue"), meta: { requiresAuth: false } }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem("token");

  if (to.meta.requiresAuth && !token) {
    next("/login");
    return;
  }

  if ((to.path === "/login" || to.path === "/register") && token) {
    next("/");
    return;
  }

  next();
});

export default router;
