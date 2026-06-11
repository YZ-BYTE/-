import api from './index'

export const adminApi = {
  getPlaybackStatus() {
    return api.get('/admin/playback/status')
  },

  backfillPlaybackLinks(limit = 20) {
    return api.post('/admin/playback/backfill', null, { params: { limit } })
  },
}
