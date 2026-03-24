// 封装与后端 API 交互的逻辑（函数）导出到各个 vue 组件中使用
// 借助 axios 库创建了一个 api 实例，该实例的基础 URL 为 /api，同时设定了请求头的 Content-Type 为 application/json

import axios from 'axios'

// 创建axios对象用于发起会话
const api = axios.create({
  baseURL: '/api', // 添加/api前缀
  headers: {
    'Content-Type': 'application/json',
  },
})

// 设定返回的数据组织应该保持一致，或者保证至少有如success的判断bool值与传递信息的message信息
// 使用命名导出
export const login = async (username, password) => {
  try {
    const response = await api.post('/auth/login', {
      username,
      password,
    })
    return response.data
  } catch (error) {
    console.error('Login error:', error)
    return { success: false, message: '登录失败，请检查用户名和密码' }
  }
}

export const getUserInfo = async (userId) => {
  try {
    // 修改为 /api/usr/
    const response = await api.post('/usr/', {
      id: userId,
    })
    return response.data
  } catch (error) {
    console.error('Get user info error:', error)
    return null
  }
}