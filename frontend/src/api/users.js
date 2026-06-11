import api from './index'

export const usersApi = {
  getCurrentUser() {
    return api.get('/users/me')
  },

  updateUser(data) {
    return api.put('/users/me', data)
  },

  getUserRatings() {
    return api.get('/users/ratings')
  },

  getUserFavorites(page = 1, limit = 20) {
    return api.get('/users/favorites', { params: { page, limit } })
  },

  getUserHistory(page = 1, limit = 20) {
    return api.get('/users/history', { params: { page, limit } })
  },

  getProfilePreferences() {
    return api.get('/users/profile-preferences')
  }
}
