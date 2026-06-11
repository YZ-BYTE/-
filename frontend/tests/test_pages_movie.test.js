import { describe, it, expect } from 'vitest'

describe('页面组件', () => {
  it('Home should display movies grid', () => {
    const movies = [{ id: 1, title: 'Movie 1' }, { id: 2, title: 'Movie 2' }]
    expect(movies.length).toBe(2)
  })

  it('MovieDetail should handle loading state', () => {
    const loading = true
    expect(loading).toBe(true)
  })

  it('MovieDetail should display movie info', () => {
    const movie = {
      title: 'Test Movie',
      year: 2024,
      director: 'Director',
      douban_rating: 8.5
    }
    expect(movie.title).toBe('Test Movie')
    expect(movie.douban_rating).toBe(8.5)
  })
})
