import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path' // 用于处理路径解析

/**
 * Vite 配置文档：https://vitejs.dev/config/
 */
export default defineConfig({
  // 插件配置
  plugins: [
    vue() // 官方 Vue 插件，提供单文件组件(SFC)支持
  ],

  // 模块解析配置
  resolve: {
    // 路径别名配置
    alias: {
      '@': resolve(__dirname, 'src') // 将 @ 映射到项目根目录下的 src 文件夹，使得支持全局访问
    }
  },

  // 构建配置
  build: {
    // Rollup 打包配置 (Vite 基于 Rollup)，部署到生产环境中
    rollupOptions: {
      // 多页面入口配置
      input: {
        // 告诉 Rollup（打包工具）哪些 HTML 文件需要作为独立入口处理并确保这些 HTML 文件和它们的依赖被正确打包，这一逻辑不涉及开发服务器的路由行为
        // login/user 是一个自定义的入口名称（Key），它本身不直接关联文件路径结构，也不代表 src/pages/ 下的目录
        main: resolve(__dirname, 'index.html'),       // 主入口文件（根目录下的 index.html），index.html内设置跳转login
        login: resolve(__dirname, 'src/pages/login/index.html'),  // 登录页面入口
        dock: resolve(__dirname, 'src/pages/dock/index.html'),
        metro: resolve(__dirname, 'src/pages/metro/index.html'),
        template1: resolve(__dirname, 'src/pages/template1/index.html'),
        template2: resolve(__dirname, 'src/pages/template2/index.html'),
        // 添加新页面时需要在此处添加新入口
      },
      // 其他 Rollup 配置可在此添加...
    },
    // 其他构建选项...
  },

  // 开发服务器配置
  server: {
    // 开发服务器启动时自动打开的页面
    // open: '/src/pages/login/index.html',

    // 代理配置（解决跨域问题）
    proxy: {
      // 代理所有以 /auth 开头的请求
      //'/auth': {
        //target: 'http://localhost:5000', // 后端服务器地址
        //changeOrigin: true, // 修改请求头中的 origin 为目标地址
        // rewrite: (path) => path.replace(/^\/auth/, '') // 如果需要路径重写可取消注释
      //},

      // 代理所有以 /usr 开头的请求
      //'/usr': {
        //target: 'http://localhost:5000', // 后端服务器地址
        //changeOrigin: true,
        // rewrite: (path) => path.replace(/^\/usr/, '')
      //}
      // 可以继续添加其他代理规则...

      // 代理所有请求到后端，发往后端的请求都以/api为前缀，实际发往后端的会移除这一前缀，解耦前后端路径
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '') // 移除开头的 /api，实现重写路径
      }
    },


    // 其他服务器配置...
    // port: 3000, // 自定义端口（默认 5173）
    // https: true, // 启用 HTTPS
  },

  // vis设置
  css: {
    preprocessorOptions: {
      scss: {
        additionalData: '@import "./src/assets/styles/vis.scss'
      }
    }
  }
})