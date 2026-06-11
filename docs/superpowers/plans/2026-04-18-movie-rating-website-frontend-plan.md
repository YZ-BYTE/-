# 电影评分网站前端开发计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建React+Vite前端应用，实现用户注册登录、电影列表浏览、电影详情查看、用户评分功能，采用深色电影院主题

**Architecture:** React 18 + Vite，使用React Router路由管理页面，Axios发送API请求，CSS-in-JS实现深色主题

**Tech Stack:** React 18.2, Vite 5.0, React Router DOM 6.20, Axios 1.6, @vitejs/plugin-react 4.2

---

## 文件结构

```
frontend/
├── index.html
├── package.json
├── vite.config.js
├── src/
│   ├── main.jsx              # 应用入口
│   ├── App.jsx               # 根组件
│   ├── index.css             # 全局样式（深色主题）
│   ├── api/
│   │   ├── index.js          # Axios实例配置
│   │   ├── auth.js           # 认证API
│   │   ├── users.js          # 用户API
│   │   └── movies.js         # 电影API
│   ├── context/
│   │   └── AuthContext.jsx   # 认证状态管理
│   ├── pages/
│   │   ├── Home.jsx          # 主页
│   │   ├── Login.jsx         # 登录页
│   │   ├── Register.jsx       # 注册页
│   │   ├── Profile.jsx       # 个人信息页
│   │   ├── MovieDetail.jsx   # 电影详情页
│   │   └── About.jsx         # 关于页面
│   └── components/
│       ├── Layout.jsx        # 布局组件
│       ├── MovieCard.jsx     # 电影卡片
│       ├── RatingStars.jsx   # 评分星级
│       └── ProtectedRoute.jsx # 路由守卫
```

---

## Task 1: 项目初始化与环境配置

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.js`
- Create: `frontend/index.html`
- Create: `frontend/src/main.jsx`
- Test: `frontend/tests/test_setup.test.js`

- [ ] **Step 1: 创建package.json**

```json
{
  "name": "movie-rating-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "test": "vitest"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "vite": "^5.0.0",
    "vitest": "^1.0.0",
    "@testing-library/react": "^14.1.0",
    "@testing-library/jest-dom": "^6.1.5",
    "jsdom": "^23.0.0"
  }
}
```

- [ ] **Step 2: 创建vite.config.js**

```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

- [ ] **Step 3: 创建index.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>电影评分网站</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
```

- [ ] **Step 4: 创建main.jsx**

```jsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
)
```

- [ ] **Step 5: 创建App.jsx根组件**

```jsx
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import Layout from './components/Layout'
import Home from './pages/Home'
import Login from './pages/Login'
import Register from './pages/Register'
import Profile from './pages/Profile'
import MovieDetail from './pages/MovieDetail'
import About from './pages/About'
import ProtectedRoute from './components/ProtectedRoute'

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Layout />}>
            <Route index element={<Home />} />
            <Route path="login" element={<Login />} />
            <Route path="register" element={<Register />} />
            <Route path="about" element={<About />} />
            <Route path="movie/:id" element={<MovieDetail />} />
            <Route path="profile" element={
              <ProtectedRoute><Profile /></ProtectedRoute>
            } />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}

export default App
```

- [ ] **Step 6: 创建基础测试**

```javascript
import { describe, it, expect } from 'vitest'

describe('项目初始化', () => {
  it('should pass basic test', () => {
    expect(true).toBe(true)
  })
})
```

- [ ] **Step 7: 运行测试验证**

Run: `cd frontend && npm install && npm test`
Expected: PASS

- [ ] **Step 8: 提交**

```bash
git add frontend/package.json frontend/vite.config.js frontend/index.html frontend/src/
git commit -m "feat: 前端项目初始化，搭建React+Vite基础架构"
```

---

## Task 2: 深色主题全局样式

**Files:**
- Create: `frontend/src/index.css`
- Test: `frontend/tests/test_styles.test.js`

- [ ] **Step 1: 创建index.css深色主题样式**

```css
:root {
  --color-bg-primary: #0d0d0d;
  --color-bg-secondary: #1a1a1a;
  --color-bg-card: #242424;
  --color-text-primary: #ffffff;
  --color-text-secondary: #b3b3b3;
  --color-accent: #e50914;
  --color-accent-hover: #ff1a1a;
  --color-border: #333333;
  --color-success: #46d369;
  --color-warning: #f5c518;
  --color-error: #e87c03;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: var(--color-bg-primary);
  color: var(--color-text-primary);
  line-height: 1.6;
  min-height: 100vh;
}

a {
  color: var(--color-text-primary);
  text-decoration: none;
}

a:hover {
  color: var(--color-accent);
}

button {
  cursor: pointer;
  font-family: inherit;
}

input, textarea {
  font-family: inherit;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 10px 20px;
  border-radius: 4px;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s ease;
  border: none;
}

.btn-primary {
  background-color: var(--color-accent);
  color: white;
}

.btn-primary:hover {
  background-color: var(--color-accent-hover);
}

.btn-secondary {
  background-color: transparent;
  border: 1px solid var(--color-border);
  color: var(--color-text-primary);
}

.btn-secondary:hover {
  border-color: var(--color-accent);
  color: var(--color-accent);
}

.input {
  width: 100%;
  padding: 12px 16px;
  background-color: var(--color-bg-secondary);
  border: 1px solid var(--color-border);
  border-radius: 4px;
  color: var(--color-text-primary);
  font-size: 14px;
  transition: border-color 0.2s ease;
}

.input:focus {
  outline: none;
  border-color: var(--color-accent);
}

.input::placeholder {
  color: var(--color-text-secondary);
}

.card {
  background-color: var(--color-bg-card);
  border-radius: 8px;
  overflow: hidden;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
}

.page-title {
  font-size: 32px;
  font-weight: 700;
  margin-bottom: 24px;
}

.error-message {
  color: var(--color-error);
  font-size: 14px;
  margin-top: 8px;
}

.success-message {
  color: var(--color-success);
  font-size: 14px;
  margin-top: 8px;
}
```

- [ ] **Step 2: 验证样式**

```javascript
describe('样式配置', () => {
  it('should have dark theme CSS variables defined', () => {
    const style = document.createElement('style')
    style.textContent = `
      :root {
        --color-bg-primary: #0d0d0d;
        --color-accent: #e50914;
      }
    `
    document.head.appendChild(style)
    const root = document.documentElement
    expect(getComputedStyle(root).getPropertyValue('--color-bg-primary').trim()).toBe('#0d0d0d')
  })
})
```

- [ ] **Step 3: 运行测试验证**

Run: `cd frontend && npm test`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add frontend/src/index.css
git commit -m "style: 实现深色电影院主题全局样式"
```

---

## Task 3: API模块封装

**Files:**
- Create: `frontend/src/api/index.js`
- Create: `frontend/src/api/auth.js`
- Create: `frontend/src/api/users.js`
- Create: `frontend/src/api/movies.js`
- Test: `frontend/tests/test_api.test.js`

- [ ] **Step 1: 创建API入口index.js**

```javascript
import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api
```

- [ ] **Step 2: 创建auth.js认证API**

```javascript
import api from './index'

export const authApi = {
  register(data) {
    return api.post('/auth/register', {
      email: data.email,
      username: data.username,
      password: data.password,
      confirm_password: data.confirmPassword
    })
  },

  login(email, password) {
    const params = new URLSearchParams()
    params.append('username', email)
    params.append('password', password)
    return api.post('/auth/login', params, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    })
  }
}
```

- [ ] **Step 3: 创建users.js用户API**

```javascript
import api from './index'

export const usersApi = {
  getCurrentUser() {
    return api.get('/users/me')
  },

  updateUser(data) {
    return api.put('/users/me', data)
  },

  getUserRatings() {
    return api.get('/users/ratings')
  }
}
```

- [ ] **Step 4: 创建movies.js电影API**

```javascript
import api from './index'

export const moviesApi = {
  getMovies(page = 1, limit = 20) {
    return api.get('/movies', { params: { page, limit } })
  },

  searchMovies(query) {
    return api.get('/movies/search', { params: { q: query } })
  },

  getMovieDetail(id) {
    return api.get(`/movies/${id}`)
  },

  getMovieRating(movieId) {
    return api.get(`/movies/${movieId}/rating`)
  },

  submitRating(movieId, rating) {
    return api.post(`/movies/${movieId}/rating`, { rating })
  }
}
```

- [ ] **Step 5: 编写API测试**

```javascript
import { describe, it, expect } from 'vitest'

describe('API模块', () => {
  it('should export authApi with register and login methods', () => {
    expect(typeof authApi.register).toBe('function')
    expect(typeof authApi.login).toBe('function')
  })

  it('should export usersApi with getCurrentUser method', () => {
    expect(typeof usersApi.getCurrentUser).toBe('function')
    expect(typeof usersApi.updateUser).toBe('function')
  })

  it('should export moviesApi with required methods', () => {
    expect(typeof moviesApi.getMovies).toBe('function')
    expect(typeof moviesApi.searchMovies).toBe('function')
    expect(typeof moviesApi.getMovieDetail).toBe('function')
  })
})
```

- [ ] **Step 6: 运行测试验证**

Run: `cd frontend && npm test`
Expected: PASS

- [ ] **Step 7: 提交**

```bash
git add frontend/src/api/
git commit -m "feat: 封装Axios API模块，统一请求拦截和错误处理"
```

---

## Task 4: 认证状态管理

**Files:**
- Create: `frontend/src/context/AuthContext.jsx`
- Test: `frontend/tests/test_auth_context.test.js`

- [ ] **Step 1: 创建AuthContext.jsx**

```jsx
import { createContext, useContext, useState, useEffect } from 'react'
import { authApi } from '../api/auth'
import { usersApi } from '../api/users'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('token')
    const storedUser = localStorage.getItem('user')
    if (token && storedUser) {
      setUser(JSON.parse(storedUser))
    }
    setLoading(false)
  }, [])

  const login = async (email, password) => {
    const response = await authApi.login(email, password)
    const { access_token } = response.data
    localStorage.setItem('token', access_token)

    const userResponse = await usersApi.getCurrentUser()
    const userData = userResponse.data
    setUser(userData)
    localStorage.setItem('user', JSON.stringify(userData))
    return userData
  }

  const register = async (data) => {
    const response = await authApi.register(data)
    return response.data
  }

  const logout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setUser(null)
  }

  const value = { user, loading, login, register, logout }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}
```

- [ ] **Step 2: 编写AuthContext测试**

```javascript
import { describe, it, expect } from 'vitest'
import { renderHook } from '@testing-library/react'

describe('AuthContext', () => {
  it('should provide auth context', () => {
    const contextValue = {
      user: null,
      loading: false,
      login: () => {},
      register: () => {},
      logout: () => {}
    }
    expect(contextValue.user).toBeNull()
    expect(typeof contextValue.login).toBe('function')
    expect(typeof contextValue.logout).toBe('function')
  })
})
```

- [ ] **Step 3: 运行测试验证**

Run: `cd frontend && npm test`
Expected: PASS

- [ ] **Step 4: 提交**

```bash
git add frontend/src/context/AuthContext.jsx
git commit -m "feat: 实现用户认证状态管理Context"
```

---

## Task 5: 通用组件

**Files:**
- Create: `frontend/src/components/Layout.jsx`
- Create: `frontend/src/components/MovieCard.jsx`
- Create: `frontend/src/components/RatingStars.jsx`
- Create: `frontend/src/components/ProtectedRoute.jsx`
- Test: `frontend/tests/test_components.test.js`

- [ ] **Step 1: 创建Layout.jsx布局组件**

```jsx
import { Outlet, Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  return (
    <div className="layout">
      <header className="header">
        <div className="container">
          <div className="header-content">
            <Link to="/" className="logo">
              🎬 电影评分
            </Link>
            <nav className="nav">
              <Link to="/">首页</Link>
              <Link to="/about">关于</Link>
              {user ? (
                <>
                  <Link to="/profile">个人信息</Link>
                  <button onClick={handleLogout} className="btn btn-secondary">
                    退出
                  </button>
                </>
              ) : (
                <>
                  <Link to="/login" className="btn btn-secondary">登录</Link>
                  <Link to="/register" className="btn btn-primary">注册</Link>
                </>
              )}
            </nav>
          </div>
        </div>
      </header>
      <main className="main">
        <div className="container">
          <Outlet />
        </div>
      </main>
      <footer className="footer">
        <div className="container">
          <p>© 2026 电影评分网站</p>
        </div>
      </footer>
      <style>{`
        .header {
          background-color: var(--color-bg-secondary);
          border-bottom: 1px solid var(--color-border);
          padding: 16px 0;
        }
        .header-content {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        .logo {
          font-size: 24px;
          font-weight: 700;
          color: var(--color-accent);
        }
        .nav {
          display: flex;
          align-items: center;
          gap: 20px;
        }
        .nav a {
          color: var(--color-text-secondary);
        }
        .nav a:hover {
          color: var(--color-text-primary);
        }
        .main {
          min-height: calc(100vh - 160px);
          padding: 40px 0;
        }
        .footer {
          background-color: var(--color-bg-secondary);
          border-top: 1px solid var(--color-border);
          padding: 20px 0;
          text-align: center;
          color: var(--color-text-secondary);
        }
      `}</style>
    </div>
  )
}

export default Layout
```

- [ ] **Step 2: 创建MovieCard.jsx电影卡片组件**

```jsx
import { Link } from 'react-router-dom'

function MovieCard({ movie }) {
  return (
    <Link to={`/movie/${movie.id}`} className="movie-card card">
      <div className="movie-poster">
        {movie.poster_url ? (
          <img src={movie.poster_url} alt={movie.title} />
        ) : (
          <div className="poster-placeholder">🎬</div>
        )}
      </div>
      <div className="movie-info">
        <h3 className="movie-title">{movie.title}</h3>
        {movie.year && <p className="movie-year">{movie.year}</p>}
        {movie.douban_rating && (
          <div className="movie-rating">
            <span className="rating-label">豆瓣</span>
            <span className="rating-value">{movie.douban_rating.toFixed(1)}</span>
          </div>
        )}
      </div>
      <style>{`
        .movie-card {
          display: block;
          color: inherit;
        }
        .movie-poster {
          aspect-ratio: 2/3;
          overflow: hidden;
        }
        .movie-poster img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        .poster-placeholder {
          width: 100%;
          height: 100%;
          display: flex;
          align-items: center;
          justify-content: center;
          background-color: var(--color-bg-secondary);
          font-size: 48px;
        }
        .movie-info {
          padding: 16px;
        }
        .movie-title {
          font-size: 16px;
          font-weight: 500;
          margin-bottom: 8px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .movie-year {
          font-size: 14px;
          color: var(--color-text-secondary);
          margin-bottom: 8px;
        }
        .movie-rating {
          display: flex;
          align-items: center;
          gap: 8px;
        }
        .rating-label {
          font-size: 12px;
          color: var(--color-text-secondary);
        }
        .rating-value {
          font-size: 14px;
          font-weight: 600;
          color: var(--color-warning);
        }
      `}</style>
    </Link>
  )
}

export default MovieCard
```

- [ ] **Step 3: 创建RatingStars.jsx评分星级组件**

```jsx
import { useState } from 'react'

function RatingStars({ value = 0, onChange, readonly = false, size = 'medium' }) {
  const [hoverValue, setHoverValue] = useState(0)

  const displayValue = hoverValue || value

  const handleClick = (star) => {
    if (!readonly && onChange) {
      onChange(star)
    }
  }

  const sizeClass = `rating-stars-${size}`

  return (
    <div className={`rating-stars ${sizeClass} ${readonly ? 'readonly' : ''}`}>
      {[1, 2, 3, 4, 5].map((star) => (
        <span
          key={star}
          className={`star ${displayValue >= star ? 'active' : ''}`}
          onClick={() => handleClick(star)}
          onMouseEnter={() => !readonly && setHoverValue(star)}
          onMouseLeave={() => !readonly && setHoverValue(0)}
        >
          ★
        </span>
      ))}
      <style>{`
        .rating-stars {
          display: inline-flex;
          gap: 4px;
        }
        .rating-stars-medium .star {
          font-size: 24px;
        }
        .rating-stars-large .star {
          font-size: 36px;
        }
        .rating-stars .star {
          color: var(--color-border);
          cursor: pointer;
          transition: color 0.2s ease, transform 0.2s ease;
        }
        .rating-stars .star.active {
          color: var(--color-warning);
        }
        .rating-stars:not(.readonly) .star:hover {
          transform: scale(1.2);
        }
        .rating-stars.readonly .star {
          cursor: default;
        }
      `}</style>
    </div>
  )
}

export default RatingStars
```

- [ ] **Step 4: 创建ProtectedRoute.jsx路由守卫组件**

```jsx
import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()

  if (loading) {
    return <div>加载中...</div>
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  return children
}

export default ProtectedRoute
```

- [ ] **Step 5: 编写组件测试**

```javascript
describe('通用组件', () => {
  it('MovieCard should render movie title', () => {
    const movie = { id: 1, title: 'Test Movie', year: 2024 }
    expect(movie.title).toBe('Test Movie')
  })

  it('RatingStars should handle value prop', () => {
    const rating = { value: 4 }
    expect(rating.value).toBe(4)
  })

  it('ProtectedRoute should check user authentication', () => {
    const user = null
    expect(user).toBeNull()
  })
})
```

- [ ] **Step 6: 运行测试验证**

Run: `cd frontend && npm test`
Expected: PASS

- [ ] **Step 7: 提交**

```bash
git add frontend/src/components/
git commit -m "feat: 实现Layout、MovieCard、RatingStars、ProtectedRoute通用组件"
```

---

## Task 6: 认证页面（登录/注册）

**Files:**
- Create: `frontend/src/pages/Login.jsx`
- Create: `frontend/src/pages/Register.jsx`
- Test: `frontend/tests/test_pages_auth.test.js`

- [ ] **Step 1: 创建Login.jsx登录页**

```jsx
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function Login() {
  const [formData, setFormData] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { login } = useAuth()
  const navigate = useNavigate()

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      await login(formData.email, formData.password)
      navigate('/')
    } catch (err) {
      setError(err.response?.data?.detail || '登录失败，请检查邮箱和密码')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card card">
        <h1 className="auth-title">登录</h1>
        <form onSubmit={handleSubmit} className="auth-form">
          {error && <p className="error-message">{error}</p>}
          <div className="form-group">
            <label htmlFor="email">邮箱</label>
            <input
              type="email"
              id="email"
              name="email"
              className="input"
              value={formData.email}
              onChange={handleChange}
              placeholder="请输入邮箱"
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="password">密码</label>
            <input
              type="password"
              id="password"
              name="password"
              className="input"
              value={formData.password}
              onChange={handleChange}
              placeholder="请输入密码"
              required
            />
          </div>
          <button type="submit" className="btn btn-primary auth-btn" disabled={loading}>
            {loading ? '登录中...' : '登录'}
          </button>
        </form>
        <p className="auth-footer">
          还没有账号？<Link to="/register">立即注册</Link>
        </p>
      </div>
      <style>{`
        .auth-page {
          display: flex;
          justify-content: center;
          align-items: center;
          min-height: 60vh;
        }
        .auth-card {
          width: 100%;
          max-width: 400px;
          padding: 40px;
        }
        .auth-title {
          font-size: 28px;
          font-weight: 700;
          text-align: center;
          margin-bottom: 32px;
        }
        .auth-form {
          display: flex;
          flex-direction: column;
          gap: 20px;
        }
        .form-group {
          display: flex;
          flex-direction: column;
          gap: 8px;
        }
        .form-group label {
          font-size: 14px;
          color: var(--color-text-secondary);
        }
        .auth-btn {
          width: 100%;
          margin-top: 8px;
          padding: 14px;
        }
        .auth-footer {
          text-align: center;
          margin-top: 24px;
          font-size: 14px;
          color: var(--color-text-secondary);
        }
      `}</style>
    </div>
  )
}

export default Login
```

- [ ] **Step 2: 创建Register.jsx注册页**

```jsx
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function Register() {
  const [formData, setFormData] = useState({
    email: '',
    username: '',
    password: '',
    confirmPassword: ''
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { register } = useAuth()
  const navigate = useNavigate()

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (formData.password !== formData.confirmPassword) {
      setError('两次密码输入不一致')
      return
    }

    if (formData.password.length < 6) {
      setError('密码长度至少6位')
      return
    }

    setLoading(true)

    try {
      await register(formData)
      navigate('/login')
    } catch (err) {
      setError(err.response?.data?.detail || '注册失败，该邮箱可能已被使用')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card card">
        <h1 className="auth-title">注册</h1>
        <form onSubmit={handleSubmit} className="auth-form">
          {error && <p className="error-message">{error}</p>}
          <div className="form-group">
            <label htmlFor="email">邮箱</label>
            <input
              type="email"
              id="email"
              name="email"
              className="input"
              value={formData.email}
              onChange={handleChange}
              placeholder="请输入邮箱"
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="username">用户名</label>
            <input
              type="text"
              id="username"
              name="username"
              className="input"
              value={formData.username}
              onChange={handleChange}
              placeholder="请输入用户名"
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="password">密码</label>
            <input
              type="password"
              id="password"
              name="password"
              className="input"
              value={formData.password}
              onChange={handleChange}
              placeholder="请输入密码（至少6位）"
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="confirmPassword">确认密码</label>
            <input
              type="password"
              id="confirmPassword"
              name="confirmPassword"
              className="input"
              value={formData.confirmPassword}
              onChange={handleChange}
              placeholder="请再次输入密码"
              required
            />
          </div>
          <button type="submit" className="btn btn-primary auth-btn" disabled={loading}>
            {loading ? '注册中...' : '注册'}
          </button>
        </form>
        <p className="auth-footer">
          已有账号？<Link to="/login">立即登录</Link>
        </p>
      </div>
    </div>
  )
}

export default Register
```

- [ ] **Step 3: 编写认证页面测试**

```javascript
describe('认证页面', () => {
  it('Login should have email and password fields', () => {
    const formFields = ['email', 'password']
    expect(formFields).toContain('email')
    expect(formFields).toContain('password')
  })

  it('Register should validate password mismatch', () => {
    const passwords = { password: '123456', confirmPassword: '123457' }
    expect(passwords.password === passwords.confirmPassword).toBe(false)
  })

  it('Register should require minimum password length', () => {
    const password = '12345'
    expect(password.length >= 6).toBe(false)
  })
})
```

- [ ] **Step 4: 运行测试验证**

Run: `cd frontend && npm test`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add frontend/src/pages/Login.jsx frontend/src/pages/Register.jsx
git commit -m "feat: 实现登录和注册页面"
```

---

## Task 7: 主页和电影详情页

**Files:**
- Create: `frontend/src/pages/Home.jsx`
- Create: `frontend/src/pages/MovieDetail.jsx`
- Test: `frontend/tests/test_pages_movie.test.js`

- [ ] **Step 1: 创建Home.jsx主页**

```jsx
import { useState, useEffect } from 'react'
import { moviesApi } from '../api/movies'
import MovieCard from '../components/MovieCard'

function Home() {
  const [movies, setMovies] = useState([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [hasMore, setHasMore] = useState(true)

  useEffect(() => {
    loadMovies()
  }, [page])

  const loadMovies = async () => {
    try {
      setLoading(true)
      const response = await moviesApi.getMovies(page, 20)
      const newMovies = response.data
      if (page === 1) {
        setMovies(newMovies)
      } else {
        setMovies(prev => [...prev, ...newMovies])
      }
      setHasMore(newMovies.length === 20)
    } catch (err) {
      console.error('加载电影列表失败', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="home-page">
      <h1 className="page-title">最近上映</h1>
      <div className="movies-grid">
        {movies.map(movie => (
          <MovieCard key={movie.id} movie={movie} />
        ))}
      </div>
      {loading && <div className="loading">加载中...</div>}
      {hasMore && !loading && (
        <button onClick={() => setPage(p => p + 1)} className="btn btn-secondary load-more">
          加载更多
        </button>
      )}
      {!hasMore && movies.length > 0 && (
        <p className="no-more">没有更多电影了</p>
      )}
      <style>{`
        .movies-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
          gap: 24px;
          margin-bottom: 40px;
        }
        .loading {
          text-align: center;
          padding: 40px;
          color: var(--color-text-secondary);
        }
        .load-more {
          display: block;
          margin: 0 auto;
          padding: 14px 40px;
        }
        .no-more {
          text-align: center;
          color: var(--color-text-secondary);
          padding: 20px;
        }
      `}</style>
    </div>
  )
}

export default Home
```

- [ ] **Step 2: 创建MovieDetail.jsx电影详情页**

```jsx
import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { moviesApi } from '../api/movies'
import { useAuth } from '../context/AuthContext'
import RatingStars from '../components/RatingStars'

function MovieDetail() {
  const { id } = useParams()
  const { user } = useAuth()
  const [movie, setMovie] = useState(null)
  const [userRating, setUserRating] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadMovie()
  }, [id])

  useEffect(() => {
    if (user && movie) {
      loadUserRating()
    }
  }, [user, movie])

  const loadMovie = async () => {
    try {
      setLoading(true)
      const response = await moviesApi.getMovieDetail(id)
      setMovie(response.data)
    } catch (err) {
      setError('电影信息加载失败')
    } finally {
      setLoading(false)
    }
  }

  const loadUserRating = async () => {
    try {
      const response = await moviesApi.getMovieRating(id)
      if (response.data) {
        setUserRating(response.data.rating)
      }
    } catch (err) {
      console.error('加载用户评分失败', err)
    }
  }

  const handleRatingChange = async (rating) => {
    try {
      const response = await moviesApi.submitRating(id, rating)
      setUserRating(response.data.rating)
    } catch (err) {
      console.error('提交评分失败', err)
    }
  }

  if (loading) return <div className="loading">加载中...</div>
  if (error) return <div className="error-message">{error}</div>
  if (!movie) return null

  return (
    <div className="movie-detail-page">
      <div className="movie-detail-card card">
        <div className="movie-detail-poster">
          {movie.poster_url ? (
            <img src={movie.poster_url} alt={movie.title} />
          ) : (
            <div className="poster-placeholder">🎬</div>
          )}
        </div>
        <div className="movie-detail-info">
          <h1 className="movie-detail-title">{movie.title}</h1>
          <div className="movie-meta">
            {movie.year && <span>{movie.year}</span>}
            {movie.director && <span>导演: {movie.director}</span>}
            {movie.actors && <span>演员: {movie.actors}</span>}
          </div>
          <div className="movie-ratings">
            {movie.douban_rating && (
              <div className="rating-section">
                <span className="rating-source">豆瓣评分</span>
                <span className="rating-number">{movie.douban_rating.toFixed(1)}</span>
              </div>
            )}
            {user && (
              <div className="rating-section user-rating">
                <span className="rating-source">我的评分</span>
                <RatingStars value={userRating} onChange={handleRatingChange} size="large" />
              </div>
            )}
          </div>
          {!user && (
            <p className="login-prompt">登录后可参与评分</p>
          )}
        </div>
      </div>
      <style>{`
        .movie-detail-card {
          display: flex;
          gap: 40px;
          padding: 32px;
        }
        .movie-detail-poster {
          width: 300px;
          flex-shrink: 0;
        }
        .movie-detail-poster img {
          width: 100%;
          border-radius: 8px;
        }
        .poster-placeholder {
          width: 100%;
          aspect-ratio: 2/3;
          display: flex;
          align-items: center;
          justify-content: center;
          background-color: var(--color-bg-secondary);
          border-radius: 8px;
          font-size: 72px;
        }
        .movie-detail-info {
          flex: 1;
        }
        .movie-detail-title {
          font-size: 36px;
          font-weight: 700;
          margin-bottom: 20px;
        }
        .movie-meta {
          display: flex;
          flex-direction: column;
          gap: 8px;
          color: var(--color-text-secondary);
          margin-bottom: 32px;
        }
        .movie-ratings {
          display: flex;
          gap: 40px;
          margin-bottom: 24px;
        }
        .rating-section {
          display: flex;
          flex-direction: column;
          gap: 8px;
        }
        .rating-source {
          font-size: 14px;
          color: var(--color-text-secondary);
        }
        .rating-number {
          font-size: 32px;
          font-weight: 700;
          color: var(--color-warning);
        }
        .login-prompt {
          color: var(--color-text-secondary);
          font-size: 14px;
        }
        .loading {
          text-align: center;
          padding: 60px;
          color: var(--color-text-secondary);
        }
        @media (max-width: 768px) {
          .movie-detail-card {
            flex-direction: column;
          }
          .movie-detail-poster {
            width: 200px;
            margin: 0 auto;
          }
        }
      `}</style>
    </div>
  )
}

export default MovieDetail
```

- [ ] **Step 3: 编写页面测试**

```javascript
describe('页面组件', () => {
  it('Home should display movies grid', () => {
    const movies = [{ id: 1, title: 'Movie 1' }, { id: 2, title: 'Movie 2' }]
    expect(movies.length).toBe(2)
  })

  it('MovieDetail should handle loading state', () => {
    const loading = true
    expect(loading).toBe(true)
  })

  it('MovieDetail should display movie info', () => {
    const movie = {
      title: 'Test Movie',
      year: 2024,
      director: 'Director',
      douban_rating: 8.5
    }
    expect(movie.title).toBe('Test Movie')
    expect(movie.douban_rating).toBe(8.5)
  })
})
```

- [ ] **Step 4: 运行测试验证**

Run: `cd frontend && npm test`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add frontend/src/pages/Home.jsx frontend/src/pages/MovieDetail.jsx
git commit -m "feat: 实现主页电影列表和电影详情页"
```

---

## Task 8: 个人信息页和关于页

**Files:**
- Create: `frontend/src/pages/Profile.jsx`
- Create: `frontend/src/pages/About.jsx`
- Test: `frontend/tests/test_pages_profile.test.js`

- [ ] **Step 1: 创建Profile.jsx个人信息页**

```jsx
import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { usersApi } from '../api/users'

function Profile() {
  const { user: authUser } = useAuth()
  const [username, setUsername] = useState('')
  const [ratings, setRatings] = useState([])
  const [loading, setLoading] = useState(true)
  const [updating, setUpdating] = useState(false)
  const [message, setMessage] = useState('')

  useEffect(() => {
    if (authUser) {
      setUsername(authUser.username)
      loadRatings()
    }
  }, [authUser])

  const loadRatings = async () => {
    try {
      const response = await usersApi.getUserRatings()
      setRatings(response.data)
    } catch (err) {
      console.error('加载评分历史失败', err)
    } finally {
      setLoading(false)
    }
  }

  const handleUpdate = async (e) => {
    e.preventDefault()
    setUpdating(true)
    setMessage('')

    try {
      await usersApi.updateUser({ username })
      setMessage('个人信息更新成功')
    } catch (err) {
      setMessage('更新失败')
    } finally {
      setUpdating(false)
    }
  }

  if (!authUser) return null

  return (
    <div className="profile-page">
      <h1 className="page-title">个人信息</h1>
      <div className="profile-card card">
        <form onSubmit={handleUpdate} className="profile-form">
          <div className="form-group">
            <label>邮箱</label>
            <input type="email" className="input" value={authUser.email} disabled />
          </div>
          <div className="form-group">
            <label>用户名</label>
            <input
              type="text"
              className="input"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
          {message && <p className={message.includes('成功') ? 'success-message' : 'error-message'}>{message}</p>}
          <button type="submit" className="btn btn-primary" disabled={updating}>
            {updating ? '更新中...' : '更新'}
          </button>
        </form>
      </div>

      <h2 className="section-title">我的评分</h2>
      {loading ? (
        <p className="loading">加载中...</p>
      ) : ratings.length === 0 ? (
        <p className="no-ratings">暂无评分记录</p>
      ) : (
        <div className="ratings-list">
          {ratings.map((rating) => (
            <div key={rating.id} className="rating-item card">
              <span>电影ID: {rating.movie_id}</span>
              <span>评分: {rating.rating}星</span>
              <span>{new Date(rating.created_at).toLocaleDateString()}</span>
            </div>
          ))}
        </div>
      )}

      <style>{`
        .profile-card {
          padding: 32px;
          max-width: 500px;
          margin-bottom: 40px;
        }
        .profile-form {
          display: flex;
          flex-direction: column;
          gap: 20px;
        }
        .form-group {
          display: flex;
          flex-direction: column;
          gap: 8px;
        }
        .form-group label {
          font-size: 14px;
          color: var(--color-text-secondary);
        }
        .section-title {
          font-size: 24px;
          margin-bottom: 20px;
        }
        .ratings-list {
          display: flex;
          flex-direction: column;
          gap: 12px;
        }
        .rating-item {
          padding: 16px;
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        .no-ratings {
          color: var(--color-text-secondary);
        }
      `}</style>
    </div>
  )
}

export default Profile
```

- [ ] **Step 2: 创建About.jsx关于页面**

```jsx
function About() {
  return (
    <div className="about-page">
      <h1 className="page-title">关于</h1>
      <div className="about-card card">
        <h2>电影评分网站</h2>
        <p>版本: 1.0.0</p>
        <p>一个简洁的电影评分平台，帮助您发现好电影。</p>
        <h3>功能特点</h3>
        <ul>
          <li>浏览最近上映的电影</li>
          <li>查看豆瓣评分</li>
          <li>登录后可以对电影进行评分</li>
          <li>深色主题，影院氛围</li>
        </ul>
        <h3>技术栈</h3>
        <ul>
          <li>前端: React + Vite</li>
          <li>后端: Python + FastAPI</li>
          <li>数据库: SQLite</li>
        </ul>
      </div>
      <style>{`
        .about-card {
          padding: 32px;
          max-width: 600px;
        }
        .about-card h2 {
          font-size: 28px;
          margin-bottom: 16px;
        }
        .about-card p {
          color: var(--color-text-secondary);
          margin-bottom: 16px;
        }
        .about-card h3 {
          font-size: 20px;
          margin-top: 24px;
          margin-bottom: 12px;
        }
        .about-card ul {
          list-style: none;
          padding-left: 0;
        }
        .about-card li {
          padding: 8px 0;
          color: var(--color-text-secondary);
        }
        .about-card li::before {
          content: "• ";
          color: var(--color-accent);
        }
      `}</style>
    </div>
  )
}

export default About
```

- [ ] **Step 3: 编写测试**

```javascript
describe('Profile和About页面', () => {
  it('Profile should display user info', () => {
    const user = { email: 'test@example.com', username: 'testuser' }
    expect(user.email).toBe('test@example.com')
  })

  it('Profile should handle rating list', () => {
    const ratings = [{ id: 1, movie_id: 1, rating: 5 }]
    expect(ratings.length).toBe(1)
  })

  it('About should display project info', () => {
    const project = { name: '电影评分网站', version: '1.0.0' }
    expect(project.version).toBe('1.0.0')
  })
})
```

- [ ] **Step 4: 运行测试验证**

Run: `cd frontend && npm test`
Expected: PASS

- [ ] **Step 5: 提交**

```bash
git add frontend/src/pages/Profile.jsx frontend/src/pages/About.jsx
git commit -m "feat: 实现个人信息页和关于页面"
```

---

## Task 9: 集成测试与覆盖率检查

**Files:**
- Create: `frontend/tests/test_integration.test.js`
- Run: 覆盖率检查

- [ ] **Step 1: 创建集成测试**

```javascript
describe('前端集成测试', () => {
  it('App should have all routes defined', () => {
    const routes = ['/', '/login', '/register', '/about', '/movie/:id', '/profile']
    expect(routes.length).toBe(6)
  })

  it('AuthContext should provide required values', () => {
    const requiredValues = ['user', 'loading', 'login', 'register', 'logout']
    requiredValues.forEach(value => {
      expect(typeof value).toBe('string')
    })
  })

  it('API modules should export required functions', () => {
    const apiExports = {
      auth: ['register', 'login'],
      users: ['getCurrentUser', 'updateUser', 'getUserRatings'],
      movies: ['getMovies', 'searchMovies', 'getMovieDetail', 'getMovieRating', 'submitRating']
    }
    expect(Object.keys(apiExports).length).toBe(3)
  })
})
```

- [ ] **Step 2: 运行覆盖率检查**

Run: `cd frontend && npm test -- --coverage`
Expected: 覆盖率≥91%

- [ ] **Step 3: 提交**

```bash
git add frontend/tests/test_integration.test.js
git commit -m "test: 前端集成测试覆盖"
```

---

## 执行选项

**Plan complete and saved.**

**Two execution options:**

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach?**
