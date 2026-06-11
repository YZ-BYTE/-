import api from './index'

export const moviesApi = {
  getMovies(page = 1, limit = 20, sortBy = 'year') {
    return api.get('/movies', { params: { page, limit, sort_by: sortBy } })
  },

  getHomeSections() {
    return api.get('/movies/home')
  },

  refreshMovies(pages = 1) {
    return api.post('/movies/refresh', null, { params: { pages } })
  },

  getNowPlaying(page = 1) {
    return api.get('/movies/now-playing', { params: { page } })
  },

  getComingSoon(page = 1) {
    return api.get('/movies/coming-soon', { params: { page } })
  },

  searchMovies(query, page = 1, limit = 20, sortBy = 'rating') {
    return api.get('/movies/search', { params: { q: query, page, limit, sort_by: sortBy } })
  },

  aiSearchMovies(query, page = 1, limit = 10) {
    return api.post('/ai/search', { query, page, limit })
  },

  getForYouRecommendations(limit = 8) {
    return api.get('/recommendations/for-you', { params: { limit } })
  },

  getSimilarMovies(movieId, limit = 8) {
    return api.get(`/recommendations/similar/${movieId}`, { params: { limit } })
  },

  getMovieDetail(id) {
    return api.get(`/movies/${id}`)
  },

  getMovieRating(movieId) {
    return api.get(`/movies/${movieId}/rating`)
  },

  submitRating(movieId, rating) {
    return api.post(`/movies/${movieId}/rating`, { rating })
  }
}
