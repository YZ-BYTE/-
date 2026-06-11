// 测试登录API
import axios from 'axios';

// 创建API实例，模拟前端的API配置
const api = axios.create({
  baseURL: 'http://localhost:8001/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// 测试登录
async function testLogin() {
  try {
    console.log('测试登录...');
    const response = await api.post('/auth/login', 
      'username=newuser2024@test.com&password=test123',
      {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
      }
    );
    console.log('登录成功:', response.data);
  } catch (error) {
    console.error('登录失败:', error);
    console.error('错误详情:', error.response?.data);
  }
}

// 运行测试
testLogin();
