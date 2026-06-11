import api from './index'

export const historyApi = {
  getHistory(page = 1, limit = 20) {
    return api.get('/history', { params: { page, limit } })
  },

  recordView(movieId) {
    return api.post('/history/view', { movie_id: Number(movieId) })
  },

  recordSearch(movieId) {
    return api.post('/history/search', { movie_id: Number(movieId) })
  }
}
