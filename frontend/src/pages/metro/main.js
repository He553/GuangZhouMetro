// main.js
import { createApp } from 'vue'
import GuangzhouMetro from '../../components/Dock/metro.vue'
import '@/assets/styles/style.css' // 引入全局样式

// 创建Vue应用
const app = createApp(GuangzhouMetro)

// 可以在这里添加全局组件或插件
app.mount('#app')