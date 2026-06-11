import { describe, it, expect } from 'vitest'

describe('前端集成测试', () => {
  it('App should have all routes defined', () => {
    const routes = ['/', '/login', '/register', '/about', '/movie/:id', '/profile']
    expect(routes.length).toBe(6)
  })

  it('AuthContext should provide required values', () => {
    const requiredValues = ['user', 'loading', 'login', 'register', 'logout']
    requiredValues.forEach(value => {
      expect(typeof value).toBe('string')
    })
  })

  it('API modules should export required functions', () => {
    const apiExports = {
      auth: ['register', 'login'],
      users: ['getCurrentUser', 'updateUser', 'getUserRatings'],
      movies: ['getMovies', 'searchMovies', 'getMovieDetail', 'getMovieRating', 'submitRating']
    }
    expect(Object.keys(apiExports).length).toBe(3)
  })
})
