// 测试前端API调用
import axios from 'axios';

// 创建API实例，模拟前端的API配置
const api = axios.create({
  baseURL: 'http://localhost:8001/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// 测试获取电影列表
async function testGetMovies() {
  try {
    console.log('测试获取电影列表...');
    const response = await api.get('/movies', { params: { page: 1, limit: 20 } });
    console.log('电影数据:', response.data);
    console.log('电影数量:', response.data.length);
  } catch (error) {
    console.error('获取电影列表失败:', error);
  }
}

// 运行测试
testGetMovies();
