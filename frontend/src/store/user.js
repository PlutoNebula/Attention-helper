import { defineStore } from "pinia";

const getStoredUser = () => {
  const storedUser = localStorage.getItem("user");

  if (!storedUser) {
    return null;
  }

  try {
    return JSON.parse(storedUser);
  } catch (error) {
    console.error("Failed to parse stored user:", error);
    localStorage.removeItem("user");
    return null;
  }
};

export const useUserStore = defineStore("user", {
  state: () => ({
    user: getStoredUser(),
    token: localStorage.getItem("token") || null
  }),
  
  getters: {
    isLoggedIn: (state) => !!state.token,
    userName: (state) =>
      state.user?.name ||
      state.user?.username ||
      state.user?.nickname ||
      state.user?.email ||
      ""
  },
  
  actions: {
    setUser(user) {
      this.user = user;
      if (user) {
        localStorage.setItem("user", JSON.stringify(user));
      } else {
        localStorage.removeItem("user");
      }
    },
    
    setToken(token) {
      this.token = token;
      if (token) {
        localStorage.setItem("token", token);
      } else {
        localStorage.removeItem("token");
      }
    },
    
    logout() {
      this.setUser(null);
      this.setToken(null);
    }
  }
});
