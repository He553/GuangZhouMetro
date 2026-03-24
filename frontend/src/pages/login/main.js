// 当前index.html挂载的 Vue 应用的入口文件
// 创建 Vue 应用实例，并且将指定的组件挂载到 HTML 页面里特定的 DOM 节点上
import {createApp} from 'vue'
import Login from '@/components/Auth/Login.vue'

// 创建Login.vue的实例，并关联节点名app，挂载在html中<div id="app"></div>的位置后
// <script type="module" src="./main.js"></script> --> 在上述挂载指定后中还应该有一个用于引入main.js的标签
createApp(Login).mount('#app')
