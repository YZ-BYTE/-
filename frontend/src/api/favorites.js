import api from './index'

export const favoritesApi = {
  getFavorites(page = 1, limit = 20) {
    return api.get('/favorites', { params: { page, limit } })
  },

  getFavoriteStatus(movieId) {
    return api.get(`/favorites/${movieId}/status`)
  },

  addFavorite(movieId) {
    return api.post(`/favorites/${movieId}`)
  },

  removeFavorite(movieId) {
    return api.delete(`/favorites/${movieId}`)
  }
}
