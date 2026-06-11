import { Link, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  return (
    <div className="layout-shell">
      <header className="site-header">
        <div className="container site-header-inner">
          <Link to="/" className="site-logo">
            ScreenScore
          </Link>
          <nav className="site-nav">
            <Link to="/">首页</Link>
            <Link to="/search">搜索</Link>
            <Link to="/about">关于</Link>
            {user ? (
              <>
                <Link to="/profile">个人中心</Link>
                <Link to="/admin/playback">播放源管理</Link>
                <button onClick={handleLogout} className="btn btn-secondary">
                  退出登录
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="btn btn-secondary">
                  登录
                </Link>
                <Link to="/register" className="btn btn-primary">
                  注册
                </Link>
              </>
            )}
          </nav>
        </div>
      </header>
      <main className="site-main">
        <div className="container">
          <Outlet />
        </div>
      </main>
      <footer className="site-footer">
        <div className="container">
          <p>2026 ScreenScore 电影发现平台</p>
        </div>
      </footer>
    </div>
  )
}

export default Layout
