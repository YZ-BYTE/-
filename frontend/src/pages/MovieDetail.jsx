import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { moviesApi } from '../api/movies'
import MovieCard from '../components/MovieCard'
import RatingStars from '../components/RatingStars'
import { useAuth } from '../context/AuthContext'
import { useFavorites } from '../hooks/useFavorites'
import { useHistory } from '../hooks/useHistory'
import { getMoviePosterUrl } from '../utils/image'
import { getOfficialPlaybackSearchLinks } from '../utils/playback'

function MovieDetail() {
  const { id } = useParams()
  const { user } = useAuth()
  const { favorited, loading: favoriteLoading, toggleFavorite } = useFavorites(id)
  const { recordView } = useHistory()
  const [movie, setMovie] = useState(null)
  const [userRating, setUserRating] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [similarItems, setSimilarItems] = useState([])

  useEffect(() => {
    const loadMovie = async () => {
      try {
        setLoading(true)
        const response = await moviesApi.getMovieDetail(id)
        setMovie(response.data)
      } catch {
        setError('电影信息加载失败')
      } finally {
        setLoading(false)
      }
    }

    loadMovie()
  }, [id])

  useEffect(() => {
    moviesApi.getSimilarMovies(id, 6)
      .then((response) => {
        setSimilarItems(response.data?.data?.items || [])
      })
      .catch((loadError) => {
        console.error('加载相似电影失败', loadError)
        setSimilarItems([])
      })
  }, [id])

  useEffect(() => {
    if (!user || !movie) return

    moviesApi.getMovieRating(id)
      .then((response) => {
        if (response.data) {
          setUserRating(response.data.rating)
        }
      })
      .catch((loadError) => {
        console.error('加载用户评分失败', loadError)
      })

    recordView(id).catch((recordError) => {
      console.error('记录浏览历史失败', recordError)
    })
  }, [id, movie, user])

  const handleRatingChange = async (rating) => {
    try {
      const response = await moviesApi.submitRating(id, rating)
      setUserRating(response.data.rating)
    } catch (submitError) {
      console.error('提交评分失败', submitError)
    }
  }

  if (loading) return <div className="panel-tip">正在加载详情...</div>
  if (error) return <div className="error-message">{error}</div>
  if (!movie) return null

  const posterUrl = getMoviePosterUrl(movie.local_poster_path, movie.poster_url)
  const officialPlaybackLinks = getOfficialPlaybackSearchLinks(movie)

  return (
    <div className="detail-page">
      <section className="detail-hero card">
        <div className="detail-poster">
          {posterUrl ? (
            <img src={posterUrl} alt={movie.title} />
          ) : (
            <div className="poster-placeholder">无海报</div>
          )}
        </div>
        <div className="detail-content">
          <p className="eyebrow">电影详情</p>
          <h1>{movie.title}</h1>
          <p className="detail-meta">
            {movie.year || '年份未知'}
            {movie.release_date ? ` · ${movie.release_date}` : ''}
            {movie.runtime ? ` · ${movie.runtime} 分钟` : ''}
          </p>
          <div className="detail-meta-list">
            <span>导演：{movie.director || '暂无'}</span>
            <span>演员：{movie.actors || '暂无'}</span>
            <span>语言：{movie.language || '暂无'}</span>
            <span>地区：{movie.country || '暂无'}</span>
          </div>
          <div className="detail-rating-row">
            <div className="score-box">
              <span>豆瓣评分</span>
              <strong>{movie.douban_rating ? movie.douban_rating.toFixed(1) : '暂无'}</strong>
            </div>
            {user ? (
              <div className="score-box">
                <span>我的评分</span>
                <RatingStars value={userRating} onChange={handleRatingChange} size="large" />
              </div>
            ) : (
              <p className="panel-tip">登录后可评分、收藏并记录浏览历史。</p>
            )}
          </div>
          <div className="detail-playback">
            {movie.is_playable ? (
              <a
                className="btn btn-primary"
                href={movie.playback_url}
                target="_blank"
                rel="noreferrer"
              >
                播放全片
              </a>
            ) : (
              <div className="playback-search-panel">
                <p className="panel-tip">暂无直达播放页，可前往官方平台搜索</p>
                <div className="playback-link-group">
                  {officialPlaybackLinks.map((item) => (
                    <a
                      key={item.label}
                      className="btn btn-secondary"
                      href={item.href}
                      target="_blank"
                      rel="noreferrer"
                    >
                      {item.label}
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>
          {user && (
            <button className="btn btn-secondary" disabled={favoriteLoading} onClick={toggleFavorite}>
              {favorited ? '取消收藏' : '加入收藏'}
            </button>
          )}
        </div>
      </section>

      <section className="detail-section card">
        <h2>剧情简介</h2>
        <p>{movie.overview || '当前数据源暂未提供简介，已为后续 AI 搜索与推荐预留字段。'}</p>
      </section>

      <section className="detail-section card">
        <h2>相似电影</h2>
        {similarItems.length === 0 ? <p className="panel-tip">暂未生成相似电影结果。</p> : (
          <div className="movies-grid compact-grid">
            {similarItems.map((item) => (
              <div key={item.movie.id} className="card">
                <MovieCard movie={item.movie} />
                <p className="panel-tip">{item.reason}</p>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}

export default MovieDetail
