import React, { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import MovieCard from '../components/MovieCard'
import { moviesApi } from '../api/movies'
import { useAuth } from '../context/AuthContext'

const HOME_CACHE_KEY = 'home_page_cache_v2'
const HOME_CACHE_TTL_MS = 5 * 60 * 1000

function readHomeCache() {
  try {
    const raw = sessionStorage.getItem(HOME_CACHE_KEY)
    if (!raw) return null

    const parsed = JSON.parse(raw)
    if (!parsed?.savedAt || !parsed?.data) {
      sessionStorage.removeItem(HOME_CACHE_KEY)
      return null
    }

    if (Date.now() - parsed.savedAt > HOME_CACHE_TTL_MS) {
      sessionStorage.removeItem(HOME_CACHE_KEY)
      return null
    }

    return parsed.data
  } catch {
    return null
  }
}

function writeHomeCache(payload) {
  try {
    sessionStorage.setItem(
      HOME_CACHE_KEY,
      JSON.stringify({
        savedAt: Date.now(),
        data: payload,
      })
    )
  } catch {
    // ignore cache write failures
  }
}

function Home() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const cached = readHomeCache()
  const [activeTab, setActiveTab] = useState('now-playing')
  const [query, setQuery] = useState('')
  const [nowPlayingMovies, setNowPlayingMovies] = useState(cached?.nowPlayingMovies || [])
  const [comingSoonMovies, setComingSoonMovies] = useState(cached?.comingSoonMovies || [])
  const [sections, setSections] = useState(
    cached?.sections || { popular_recommendations: [], recent_high_rated: [] }
  )
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(!cached)
  const [loadingMore, setLoadingMore] = useState(false)
  const [refreshing, setRefreshing] = useState(false)
  const [message, setMessage] = useState('')
  const [forYouItems, setForYouItems] = useState([])

  const loadData = async ({ silent = false } = {}) => {
    try {
      if (!silent) {
        setLoading(true)
      }

      const [nowPlayingRes, comingSoonRes, homeRes] = await Promise.all([
        moviesApi.getNowPlaying(1),
        moviesApi.getComingSoon(1),
        moviesApi.getHomeSections(),
      ])

      const nextNowPlaying = nowPlayingRes.data || []
      const nextComingSoon = comingSoonRes.data || []
      const nextSections = homeRes.data?.data || {
        popular_recommendations: [],
        recent_high_rated: [],
      }

      setNowPlayingMovies(nextNowPlaying)
      setComingSoonMovies(nextComingSoon)
      setSections(nextSections)
      setPage(1)
      writeHomeCache({
        nowPlayingMovies: nextNowPlaying,
        comingSoonMovies: nextComingSoon,
        sections: nextSections,
      })
    } catch (error) {
      console.error('加载首页失败', error)
      setMessage('首页数据加载失败，请稍后重试')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (!cached) {
      loadData()
    }
  }, [])

  useEffect(() => {
    moviesApi.getForYouRecommendations(8)
      .then((response) => {
        setForYouItems(response.data?.data?.items || [])
      })
      .catch((error) => {
        console.error('加载个性化推荐失败', error)
        setForYouItems([])
      })
  }, [user])

  const handleSearch = (event) => {
    event.preventDefault()
    if (!query.trim()) return
    navigate(`/search?q=${encodeURIComponent(query.trim())}`)
  }

  const handleRefresh = async () => {
    try {
      setRefreshing(true)
      setMessage('')
      const response = await moviesApi.refreshMovies(2)
      const data = response.data?.data || {}
      setMessage(
        `已刷新片库：上映 ${data.now_playing || 0} 部，即将上映 ${data.coming_soon || 0} 部，新增扩展 ${data.top_movies || 0} 条`
      )
      await loadData({ silent: true })
    } catch (error) {
      console.error('刷新片库失败', error)
      setMessage('刷新失败，请稍后重试')
    } finally {
      setRefreshing(false)
    }
  }

  const handleLoadMore = async () => {
    try {
      setLoadingMore(true)
      const nextPage = page + 1
      const response = activeTab === 'now-playing'
        ? await moviesApi.getNowPlaying(nextPage)
        : await moviesApi.getComingSoon(nextPage)

      const items = response.data || []
      if (activeTab === 'now-playing') {
        setNowPlayingMovies((current) => [...current, ...items])
      } else {
        setComingSoonMovies((current) => [...current, ...items])
      }
      setPage(nextPage)
    } catch (error) {
      console.error('加载更多失败', error)
      setMessage('加载更多失败')
    } finally {
      setLoadingMore(false)
    }
  }

  const currentMovies = activeTab === 'now-playing' ? nowPlayingMovies : comingSoonMovies

  return (
    <div className="home-page">
      <section className="hero-panel card">
        <div>
          <p className="eyebrow">Phase 1</p>
          <h1>从评分网站升级为可持续扩展的电影发现平台</h1>
          <p className="hero-copy">
            首页优先读取本地缓存，后台再静默刷新最新片单。你可以主动刷新片库，持续补充电影数据。
          </p>
          {message ? <p className="panel-tip">{message}</p> : null}
        </div>
        <div className="hero-actions">
          <form className="hero-search" onSubmit={handleSearch}>
            <input
              className="input"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="搜索电影、导演、演员"
            />
            <button className="btn btn-primary" type="submit">立即搜索</button>
          </form>
          <button className="btn btn-secondary" type="button" onClick={handleRefresh} disabled={refreshing}>
            {refreshing ? '刷新中...' : '刷新片库'}
          </button>
        </div>
      </section>

      <section className="home-section">
        <div className="section-header">
          <h2>院线浏览</h2>
          <div className="tab-group">
            <button
              className={`tab-chip ${activeTab === 'now-playing' ? 'active' : ''}`}
              onClick={() => {
                setActiveTab('now-playing')
                setPage(1)
              }}
            >
              正在上映
            </button>
            <button
              className={`tab-chip ${activeTab === 'coming-soon' ? 'active' : ''}`}
              onClick={() => {
                setActiveTab('coming-soon')
                setPage(1)
              }}
            >
              即将上映
            </button>
          </div>
        </div>
        {loading ? <p className="panel-tip">正在加载电影数据...</p> : (
          <>
            <div className="movies-grid">
              {currentMovies.map((movie) => <MovieCard key={`${activeTab}-${movie.id}`} movie={movie} />)}
            </div>
            {currentMovies.length > 0 ? (
              <button className="btn btn-secondary" type="button" onClick={handleLoadMore} disabled={loadingMore}>
                {loadingMore ? '加载中...' : '加载更多'}
              </button>
            ) : null}
          </>
        )}
      </section>

      <section className="home-section">
        <div className="section-header">
          <h2>热门推荐</h2>
          <Link to="/search">查看全部</Link>
        </div>
        <div className="movies-grid compact-grid">
          {sections.popular_recommendations.map((movie) => (
            <MovieCard key={`popular-${movie.id}`} movie={movie} />
          ))}
        </div>
      </section>

      <section className="home-section">
        <div className="section-header">
          <h2>为你推荐</h2>
          <Link to="/profile">{user ? '查看画像' : '登录后更精准'}</Link>
        </div>
        <div className="movies-grid compact-grid">
          {forYouItems.map((item) => (
            <div key={`for-you-${item.movie.id}`} className="card">
              <MovieCard movie={item.movie} />
              <p className="panel-tip">{item.reason}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="home-section">
        <div className="section-header">
          <h2>最近高分</h2>
          <Link to="/profile">去个人中心</Link>
        </div>
        <div className="movies-grid compact-grid">
          {sections.recent_high_rated.map((movie) => (
            <MovieCard key={`recent-${movie.id}`} movie={movie} />
          ))}
        </div>
      </section>
    </div>
  )
}

export default Home
