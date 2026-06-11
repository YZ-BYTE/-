import React from 'react'
import { Link } from 'react-router-dom'
import { getMoviePosterUrl } from '../utils/image'

function MovieCard({ movie, onClick }) {
  const getSourceLabel = (source) => {
    if (source === 'ai') return { text: 'AI', color: '#2563eb' }
    if (source === 'maoyan') return { text: '猫眼', color: '#dc2626' }
    if (source === 'douban') return { text: '豆瓣', color: '#16a34a' }
    return { text: source || '来源', color: '#64748b' }
  }

  const sourceInfo = getSourceLabel(movie.source)
  const posterUrl = getMoviePosterUrl(movie.local_poster_path, movie.poster_url)
  const content = (
    <>
      <div className="movie-poster">
        {posterUrl ? (
          <img
            src={posterUrl}
            alt={movie.title}
            loading="lazy"
            onError={(event) => {
              event.target.style.display = 'none'
              event.target.nextSibling.style.display = 'flex'
            }}
          />
        ) : null}
        <div className="poster-placeholder" style={{ display: posterUrl ? 'none' : 'flex' }}>
          无海报
        </div>
        <span className="source-badge" style={{ backgroundColor: sourceInfo.color }}>
          {sourceInfo.text}
        </span>
      </div>
      <div className="movie-card-body">
        <h3 className="movie-title">{movie.title}</h3>
        <p className="movie-subtitle">
          {movie.year || '年份未知'}
          {movie.release_date ? ` · ${movie.release_date}` : ''}
          {movie.director ? ` · ${movie.director}` : ''}
        </p>
        <div className="movie-card-meta">
          <span>评分</span>
          <strong>{movie.douban_rating ? movie.douban_rating.toFixed(1) : '暂无'}</strong>
        </div>
      </div>
    </>
  )

  if (!movie.id) {
    return (
      <article className="movie-card card movie-card-static">
        {content}
      </article>
    )
  }

  return (
    <Link to={`/movie/${movie.id}`} className="movie-card card" onClick={onClick}>
      {content}
    </Link>
  )
}

export default MovieCard
