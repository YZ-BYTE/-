import { describe, it, expect } from 'vitest'
import api from '../src/api'
import { authApi } from '../src/api/auth'
import { usersApi } from '../src/api/users'
import { moviesApi } from '../src/api/movies'

describe('API模块', () => {
  it('should export authApi with register and login methods', () => {
    expect(typeof authApi.register).toBe('function')
    expect(typeof authApi.login).toBe('function')
  })

  it('should export usersApi with getCurrentUser method', () => {
    expect(typeof usersApi.getCurrentUser).toBe('function')
    expect(typeof usersApi.updateUser).toBe('function')
  })

  it('should export moviesApi with required methods', () => {
    expect(typeof moviesApi.getMovies).toBe('function')
    expect(typeof moviesApi.searchMovies).toBe('function')
    expect(typeof moviesApi.getMovieDetail).toBe('function')
  })

  it('keeps the frontend timeout longer than backend AI timeout', () => {
    expect(api.defaults.timeout).toBeGreaterThan(25000)
  })
})
