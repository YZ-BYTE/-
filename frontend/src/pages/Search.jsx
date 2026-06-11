import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { moviesApi } from '../api/movies'
import MovieCard from '../components/MovieCard'
import { useHistory } from '../hooks/useHistory'

function Search() {
  const [searchParams, setSearchParams] = useSearchParams()
  const initialQuery = searchParams.get('q') || ''
  const [query, setQuery] = useState(initialQuery)
  const [results, setResults] = useState([])
  const [meta, setMeta] = useState({ page: 1, limit: 20, total: 0 })
  const [mode, setMode] = useState(searchParams.get('mode') === 'ai' ? 'ai' : 'default')
  const [loading, setLoading] = useState(false)
  const [parsedQuery, setParsedQuery] = useState(null)
  const [openaiUsed, setOpenaiUsed] = useState(false)
  const [aiStatus, setAiStatus] = useState(null)
  const [message, setMessage] = useState('')
  const [querySummary, setQuerySummary] = useState('')
  const [queryRewrite, setQueryRewrite] = useState('')
  const { recordSearchClick } = useHistory()

  useEffect(() => {
    const q = searchParams.get('q') || ''
    const currentMode = searchParams.get('mode') === 'ai' ? 'ai' : 'default'
    setQuery(q)
    setMode(currentMode)

    if (!q) {
      setResults([])
      setMeta({ page: 1, limit: 20, total: 0 })
      setParsedQuery(null)
      setOpenaiUsed(false)
      setAiStatus(null)
      setQuerySummary('')
      setQueryRewrite('')
      setMessage(currentMode === 'ai' ? '请输入一句自然语言描述，例如：想看节奏快、不压抑的高分悬疑片。' : '')
      return
    }

    setLoading(true)
    setMessage('')
    const action = currentMode === 'ai'
      ? moviesApi.aiSearchMovies(q, 1, 10)
      : moviesApi.searchMovies(q, 1, 20, 'rating')

    action
      .then((response) => {
        if (currentMode === 'ai') {
          const payload = response.data?.data || {}
          setResults(payload.results || [])
          setMeta(payload.meta || { page: 1, limit: 10, total: 0 })
          setParsedQuery(payload.parsed_query || null)
          setOpenaiUsed(Boolean(payload.openai_used))
          setAiStatus({
            parsingProvider: payload.parsing_provider || 'local_rules',
            retrievalProvider: payload.retrieval_provider || 'ai_curated_unavailable',
            retrievalFallbackReason: payload.retrieval_fallback_reason || null,
          })
          setQuerySummary(payload.query_summary || payload.parsed_query?.understanding_summary || '')
          setQueryRewrite(payload.query_rewrite || payload.parsed_query?.rewritten_query || '')
          if (!payload.results || payload.results.length === 0) {
            setMessage('AI 这次没有生成可展示的影片。可以换一种描述，或者补充类型、年代、导演偏好。')
          }
        } else {
          setResults(response.data.items || [])
          setMeta(response.data.meta || { page: 1, limit: 20, total: 0 })
          setParsedQuery(null)
          setOpenaiUsed(false)
          setAiStatus(null)
          setQuerySummary('')
          setQueryRewrite('')
          if (!response.data.items || response.data.items.length === 0) {
            setMessage('没有找到匹配结果。')
          }
        }
      })
      .catch((error) => {
        console.error('搜索失败', error)
        setResults([])
        setParsedQuery(null)
        setOpenaiUsed(false)
        setAiStatus(null)
        setQuerySummary('')
        setQueryRewrite('')
        const backendErrorMessage = error?.response?.data?.detail
          || error?.response?.data?.message
          || error?.response?.data?.error
          || ''
        setMessage(
          currentMode === 'ai'
            ? (backendErrorMessage
              ? `AI 找电影失败：${backendErrorMessage}`
              : 'AI 找电影失败，请确认后端和模型配置后重试。')
            : '搜索失败，请稍后重试。'
        )
      })
      .finally(() => {
        setLoading(false)
      })
  }, [searchParams])

  const handleSubmit = (event) => {
    event.preventDefault()
    const nextQuery = query.trim()
    setSearchParams(nextQuery ? { q: nextQuery, mode } : {})
  }

  const handleModeChange = (nextMode) => {
    setMode(nextMode)
    const nextQuery = query.trim()
    setSearchParams(nextQuery ? { q: nextQuery, mode: nextMode } : { mode: nextMode })
  }

  const renderStatus = () => {
    if (mode !== 'ai') {
      return null
    }

    return (
      <div className="ai-status-panel">
        <p className={`ai-provider-badge ${openaiUsed ? 'is-openai' : 'is-local'}`}>
          {openaiUsed ? '已调用豆包' : '当前未调用在线模型'}
        </p>
        {aiStatus ? (
          <div className="ai-status-lines">
            <p className="panel-tip">
              {aiStatus.parsingProvider === 'doubao' ? '本次选片由豆包生成' : '当前未启用在线选片'}
            </p>
            <p className="panel-tip">
              {
                aiStatus.retrievalProvider === 'ai_curated_remote_backfill'
                  ? 'AI 已选片，本地缺失影片已自动补抓'
                  : aiStatus.retrievalProvider === 'ai_curated_direct'
                    ? 'AI 已选片，缺失影片直接使用 AI 信息展示'
                  : aiStatus.retrievalProvider === 'ai_curated'
                    ? 'AI 已选片，并命中本地片库'
                    : 'AI 当前不可用，未生成影片列表'
              }
            </p>
            {aiStatus.retrievalFallbackReason ? (
              <p className="panel-tip">
                  {
                    aiStatus.retrievalFallbackReason === 'invalid_ai_response'
                      ? 'AI 返回结果格式无效，本次未生成可靠片单'
                      : aiStatus.retrievalFallbackReason === 'ai_timeout'
                        ? 'AI 请求超时，请稍后重试'
                      : aiStatus.retrievalFallbackReason === 'no_ai_client'
                        ? '当前没有可用的 AI 客户端配置'
                        : 'AI 选片失败'
                  }
              </p>
            ) : null}
          </div>
        ) : null}
      </div>
    )
  }

  return (
    <div className="search-page">
      <section className="search-header card">
        <h1>搜索电影</h1>
        <div className="tab-group">
          <button
            type="button"
            className={`tab-chip ${mode === 'default' ? 'active' : ''}`}
            onClick={() => handleModeChange('default')}
          >
            普通搜索
          </button>
          <button
            type="button"
            className={`tab-chip ${mode === 'ai' ? 'active' : ''}`}
            onClick={() => handleModeChange('ai')}
          >
            AI 找电影
          </button>
        </div>
        <form className="search-form" onSubmit={handleSubmit}>
          <input
            className="input"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder={mode === 'ai' ? '例如：想看节奏快、不压抑的高分爱情片' : '输入电影名、导演或演员'}
          />
          <button className="btn btn-primary" type="submit">搜索</button>
        </form>
        {renderStatus()}
        {meta.total > 0 ? <p className="panel-tip">共找到 {meta.total} 条结果</p> : null}
        {querySummary ? <p className="panel-tip">{querySummary}</p> : null}
        {mode !== 'ai' && queryRewrite ? <p className="panel-tip">检索改写：{queryRewrite}</p> : null}
        {mode !== 'ai' && parsedQuery && (parsedQuery.genres?.length || parsedQuery.mood?.length || parsedQuery.themes?.length) ? (
          <p className="panel-tip">
            识别到：
            {parsedQuery.genres?.length ? ` 类型 ${parsedQuery.genres.join('、')}` : ''}
            {parsedQuery.mood?.length ? ` | 情绪 ${parsedQuery.mood.join('、')}` : ''}
            {parsedQuery.themes?.length ? ` | 主题 ${parsedQuery.themes.join('、')}` : ''}
            {parsedQuery.min_rating ? ` | 最低评分 ${parsedQuery.min_rating}` : ''}
          </p>
        ) : null}
        {message ? <p className="panel-tip">{message}</p> : null}
      </section>

      {loading ? <p className="panel-tip">正在搜索...</p> : null}

      <div className="movies-grid">
        {results.map((item, index) => {
          const movie = mode === 'ai' ? item.movie : item
          const reason = mode === 'ai' ? item.reason : ''
          return (
            <div key={movie.id || `${movie.title}-${movie.year || 'unknown'}-${index}`} className="card">
              <MovieCard
                movie={movie}
                onClick={() => {
                  if (movie.id) {
                    recordSearchClick(movie.id).catch(() => {})
                  }
                }}
              />
              {reason ? <p className="panel-tip">{reason}</p> : null}
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default Search
