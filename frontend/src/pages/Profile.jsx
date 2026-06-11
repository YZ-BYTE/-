import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { usersApi } from '../api/users'

function Profile() {
  const { user: authUser } = useAuth()
  const [username, setUsername] = useState('')
  const [ratings, setRatings] = useState([])
  const [favorites, setFavorites] = useState([])
  const [history, setHistory] = useState([])
  const [profilePreferences, setProfilePreferences] = useState(null)
  const [loading, setLoading] = useState(true)
  const [updating, setUpdating] = useState(false)
  const [message, setMessage] = useState('')

  useEffect(() => {
    if (!authUser) return

    setUsername(authUser.username)
    Promise.all([
      usersApi.getUserRatings(),
      usersApi.getUserFavorites(),
      usersApi.getUserHistory(),
      usersApi.getProfilePreferences()
    ])
      .then(([ratingsRes, favoritesRes, historyRes, profileRes]) => {
        setRatings(ratingsRes.data || [])
        setFavorites(favoritesRes.data?.data?.items || [])
        setHistory(historyRes.data?.data?.items || [])
        setProfilePreferences(profileRes.data?.data || null)
      })
      .catch((error) => {
        console.error('加载个人中心失败', error)
      })
      .finally(() => {
        setLoading(false)
      })
  }, [authUser])

  const handleUpdate = async (event) => {
    event.preventDefault()
    setUpdating(true)
    setMessage('')

    try {
      await usersApi.updateUser({ username })
      setMessage('个人信息更新成功')
    } catch (error) {
      setMessage('更新失败，请稍后重试')
    } finally {
      setUpdating(false)
    }
  }

  if (!authUser) return null

  return (
    <div className="profile-page">
      <section className="profile-summary card">
        <div>
          <p className="eyebrow">Account</p>
          <h1>个人中心</h1>
          <p className="panel-tip">维护账号资料，查看评分、收藏和浏览历史。</p>
        </div>
        <form onSubmit={handleUpdate} className="profile-form">
          <label>
            邮箱
            <input type="email" className="input" value={authUser.email} disabled />
          </label>
          <label>
            用户名
            <input
              type="text"
              className="input"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              required
            />
          </label>
          {message ? <p className={message.includes('成功') ? 'success-message' : 'error-message'}>{message}</p> : null}
          <button type="submit" className="btn btn-primary" disabled={updating}>
            {updating ? '正在更新...' : '更新资料'}
          </button>
        </form>
      </section>

      <section className="dashboard-grid">
        <div className="dashboard-card card dashboard-wide">
          <h2>偏好画像</h2>
          {loading ? <p className="panel-tip">正在加载...</p> : !profilePreferences ? <p className="panel-tip">画像尚未生成</p> : (
            <>
              <p className="panel-tip">{profilePreferences.preference_summary || '暂无画像摘要'}</p>
              <p className="panel-tip">偏好类型：{profilePreferences.top_genres?.join('、') || '暂无'}</p>
              <p className="panel-tip">偏好地区：{profilePreferences.top_countries?.join('、') || '暂无'}</p>
            </>
          )}
        </div>

        <div className="dashboard-card card">
          <h2>我的评分</h2>
          {loading ? <p className="panel-tip">正在加载...</p> : ratings.length === 0 ? <p className="panel-tip">暂无评分记录</p> : (
            ratings.map((rating) => (
              <Link key={rating.id} to={`/movie/${rating.movie_id}`} className="list-row">
                <span>{rating.movie?.title || `电影 ${rating.movie_id}`}</span>
                <strong>{rating.rating} / 5</strong>
              </Link>
            ))
          )}
        </div>

        <div className="dashboard-card card">
          <h2>我的收藏</h2>
          {loading ? <p className="panel-tip">正在加载...</p> : favorites.length === 0 ? <p className="panel-tip">暂无收藏记录</p> : (
            favorites.map((item) => (
              <Link key={item.id} to={`/movie/${item.movie_id}`} className="list-row">
                <span>{item.movie?.title || `电影 ${item.movie_id}`}</span>
                <strong>{new Date(item.created_at).toLocaleDateString()}</strong>
              </Link>
            ))
          )}
        </div>

        <div className="dashboard-card card dashboard-wide">
          <h2>浏览历史</h2>
          {loading ? <p className="panel-tip">正在加载...</p> : history.length === 0 ? <p className="panel-tip">暂无浏览历史</p> : (
            history.map((item) => (
              <Link key={item.id} to={`/movie/${item.movie_id}`} className="list-row">
                <span>{item.movie?.title || `电影 ${item.movie_id}`}</span>
                <strong>{item.action_type === 'search_click' ? '搜索点击' : '详情浏览'}</strong>
              </Link>
            ))
          )}
        </div>
      </section>
    </div>
  )
}

export default Profile
