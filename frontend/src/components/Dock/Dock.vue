<template>
  <div class="dock-container">
    <div class="nav-sidebar">
      <div class="logo">导览</div>
      <nav>
        <ul>
          <li
            v-for="item in navItems"
            :key="item.path"
            :class="{ active: currentPage === item.path }"
            @click="loadPage(item.path)"
            class="nav-item"
          >
            <span class="icon">{{ item.icon }}</span>
            <span class="text">{{ item.text }}</span>
          </li>
        </ul>
      </nav>
      <div class="user-info">
        <div class="avatar-container">
          <div class="avatar">{{ userInitial }}</div>
          <div class="avatar-shadow"></div>
        </div>
        <div class="name">{{ userName }}</div>
        <button @click="logout" class="logout-btn">
          <span class="btn-text">Logout</span>
          <span class="btn-shadow"></span>
        </button>
      </div>
    </div>
    <div class="content-area">
      <iframe
        v-if="currentPage"
        :src="currentPage"
        frameborder="0"
        class="content-frame"
        ref="contentFrame"
      ></iframe>
      <div v-else class="welcome-message">
        <h1>欢迎回来</h1>
        <h1 class="username-display">{{ userName }}</h1>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      currentPage: '',
      userName: '',
      userInitial: '',
      navItems: [
        { path: '/src/pages/chartpart/index.html', text: '图表分析', icon: '📄' },
        { path: '/src/pages/metro/index.html', text: '实时人流图网', icon: '🚇' },
      ]
    }
  },
  mounted() {
    const user = JSON.parse(localStorage.getItem('user'))
    if (user) {
      this.userName = user.username
      this.userInitial = this.userName.charAt(0).toUpperCase()
    }
  },
  methods: {
    loadPage(path) {
      this.currentPage = path
    },
    logout() {
      localStorage.removeItem('user')
      window.location.href = '/src/pages/login/index.html'
    }
  }
}
</script>

<style scoped>
.dock-container {
  display: flex;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
  perspective: 1000px;
}

.nav-sidebar {
  width: 250px;
  background-color: #2c3e50;
  color: white;
  display: flex;
  flex-direction: column;
  padding: 20px 0;
  box-shadow: 5px 0 15px rgba(0, 0, 0, 0.2);
  transform-style: preserve-3d;
  position: relative;
  z-index: 10;
}

.nav-sidebar::before {
  content: '';
  position: absolute;
  top: 0;
  right: -10px;
  width: 10px;
  height: 100%;
  background: linear-gradient(to left, rgba(0, 0, 0, 0.2), transparent);
  transform: rotateY(30deg);
  transform-origin: left center;
}

.logo {
  font-size: 24px;
  font-weight: bold;
  padding: 0 20px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  margin-bottom: 20px;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
}

nav ul {
  list-style: none;
  padding: 0;
  margin: 0;
  flex-grow: 1;
}

.nav-item {
  padding: 12px 20px;
  display: flex;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  position: relative;
  transform-style: preserve-3d;
  margin: 5px 15px;
  border-radius: 4px;
}

.nav-item:hover {
  background-color: rgba(255, 255, 255, 0.1);
  transform: translateX(5px) scale(1.02);
  box-shadow: 0 3px 6px rgba(0, 0, 0, 0.16), 0 3px 6px rgba(0, 0, 0, 0.23);
}

.nav-item.active {
  background-color: #42b983;
  transform: translateX(10px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
}

.nav-item.active::after {
  content: '';
  position: absolute;
  right: -10px;
  top: 50%;
  transform: translateY(-50%) rotateY(45deg);
  width: 10px;
  height: 80%;
  background-color: #42b983;
  opacity: 0.7;
}

.icon {
  margin-right: 10px;
  font-size: 18px;
  transition: transform 0.3s;
}

.nav-item:hover .icon {
  transform: scale(1.2) rotateY(10deg);
}

.text {
  font-size: 14px;
  transition: transform 0.3s;
}

.nav-item:hover .text {
  transform: translateX(5px);
}

.user-info {
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  transform-style: preserve-3d;
}

.avatar-container {
  position: relative;
  width: 60px;
  height: 60px;
  margin-bottom: 15px;
  perspective: 500px;
}

.avatar {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #42b983, #3498db);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: bold;
  color: white;
  position: relative;
  z-index: 2;
  transform: translateZ(10px);
  transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
}

.avatar-shadow {
  position: absolute;
  top: 5px;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 50%;
  filter: blur(5px);
  transform: translateZ(-5px) scale(0.95);
  transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.avatar:hover {
  transform: translateZ(15px) rotateY(15deg);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
}

.avatar:hover + .avatar-shadow {
  transform: translateZ(-10px) scale(0.9);
  filter: blur(8px);
}

.name {
  margin-bottom: 20px;
  font-size: 16px;
  font-weight: 500;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.3);
  transition: all 0.3s ease;
}

.name:hover {
  transform: scale(1.05);
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.4);
}

.logout-btn {
  position: relative;
  padding: 10px 20px;
  background: linear-gradient(to bottom, #e74c3c, #c0392b);
  color: white;
  border: none;
  border-radius: 30px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  overflow: hidden;
  transform-style: preserve-3d;
  transition: all 0.3s ease;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2),
              0 6px 0 rgba(0, 0, 0, 0.1) inset;
}

.btn-text {
  position: relative;
  z-index: 2;
}

.btn-shadow {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(to bottom, #c0392b, #a5281b);
  border-radius: 30px;
  transform: translateY(5px) translateZ(-1px);
  transition: all 0.3s ease;
}

.logout-btn:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.3),
              0 6px 0 rgba(0, 0, 0, 0.1) inset;
}

.logout-btn:hover .btn-shadow {
  transform: translateY(8px) translateZ(-1px);
}

.logout-btn:active {
  transform: translateY(1px);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2),
              0 3px 0 rgba(0, 0, 0, 0.1) inset;
}

.logout-btn:active .btn-shadow {
  transform: translateY(3px) translateZ(-1px);
}

.content-area {
  flex-grow: 1;
  background-color: #f5f5f5;
  position: relative;
}

.content-area::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 100%);
  pointer-events: none;
}

.content-frame {
  width: 100%;
  height: 100%;
  box-shadow: inset 5px 0 15px -5px rgba(0, 0, 0, 0.1);
}

.welcome-message {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #7f8c8d;
  transform-style: preserve-3d;
}

.welcome-message h1 {
  font-size: 32px;
  margin-bottom: 20px;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.welcome-message h1:hover {
  transform: translateY(-5px) rotateY(5deg);
  text-shadow: 4px 4px 8px rgba(0, 0, 0, 0.2);
}

.username-display {
  font-size: 36px;
  color: #7f8c8d;
  margin-top: 10px;
  font-weight: normal;
  background: linear-gradient(135deg, #42b983, #3498db);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  text-shadow: none;
  transition: all 0.5s ease;
}

.username-display:hover {
  transform: scale(1.05);
  background: linear-gradient(135deg, #3498db, #42b983);
}

@keyframes float {
  0%, 100% {
    transform: translateZ(10px) translateY(0);
  }
  50% {
    transform: translateZ(15px) translateY(-5px);
  }
}

.avatar-container:hover .avatar {
  animation: float 3s ease-in-out infinite;
}

@keyframes ripple {
  0% {
    transform: scale(0, 0);
    opacity: 0.5;
  }
  100% {
    transform: scale(20, 20);
    opacity: 0;
  }
}
</style>