import { useEffect, useState } from 'react'
import { moviesApi } from '../api/movies'

function TestMovies() {
  const [movies, setMovies] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadMovies()
  }, [])

  const loadMovies = async () => {
    try {
      setLoading(true)
      setError(null)
      console.log('测试电影 API 调用')
      const response = await moviesApi.getMovies(1, 20)
      setMovies(response.data.items || response.data || [])
    } catch (requestError) {
      console.error('错误:', requestError)
      setError(requestError.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="test-movies">
      <h1>测试电影 API</h1>
      {loading ? <p>加载中...</p> : null}
      {error ? <p>错误: {error}</p> : null}
      <div className="movies-list">
        {movies.map((movie) => (
          <div key={movie.id} className="movie-item">
            <h3>{movie.title}</h3>
            <p>年份: {movie.year}</p>
            <p>评分: {movie.douban_rating}</p>
          </div>
        ))}
      </div>
      <button onClick={loadMovies} className="btn btn-primary">
        重新加载
      </button>
    </div>
  )
}

export default TestMovies
