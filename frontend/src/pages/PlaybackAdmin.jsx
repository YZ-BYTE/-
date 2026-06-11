import { useEffect, useState } from 'react'
import { adminApi } from '../api/admin'

function PlaybackAdmin() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)
  const [message, setMessage] = useState('')

  const loadStats = async () => {
    const response = await adminApi.getPlaybackStatus()
    setStats(response.data?.data || null)
  }

  useEffect(() => {
    loadStats().finally(() => {
      setLoading(false)
    })
  }, [])

  const handleBackfill = async () => {
    try {
      setRunning(true)
      setMessage('')
      const response = await adminApi.backfillPlaybackLinks(20)
      const result = response.data?.data
      setMessage(`本次检查 ${result.checked} 部，新增补全 ${result.updated} 部`)
      await loadStats()
    } catch {
      setMessage('补全失败，请稍后重试')
    } finally {
      setRunning(false)
    }
  }

  return (
    <div className="profile-page">
      <section className="profile-summary card">
        <div>
          <p className="eyebrow">Admin</p>
          <h1>播放源管理</h1>
          <p className="panel-tip">查看直达播放页补全状态，并触发批量补全。</p>
        </div>
        <div className="profile-form">
          {loading || !stats ? (
            <p className="panel-tip">正在加载...</p>
          ) : (
            <>
              <p>影片总数 {stats.total_movies} 部</p>
              <p>已补全 {stats.ready_movies} 部</p>
              <p>待补全 {stats.missing_movies} 部</p>
            </>
          )}
          {message ? <p className="panel-tip">{message}</p> : null}
          <button type="button" className="btn btn-primary" onClick={handleBackfill} disabled={running}>
            {running ? '补全中...' : '批量补全播放页'}
          </button>
        </div>
      </section>
    </div>
  )
}

export default PlaybackAdmin
