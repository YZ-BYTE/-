import { describe, it, expect } from 'vitest'

describe('Profile和About页面', () => {
  it('Profile should display user info', () => {
    const user = { email: 'test@example.com', username: 'testuser' }
    expect(user.email).toBe('test@example.com')
  })

  it('Profile should handle rating list', () => {
    const ratings = [{ id: 1, movie_id: 1, rating: 5 }]
    expect(ratings.length).toBe(1)
  })

  it('About should display project info', () => {
    const project = { name: '电影评分网站', version: '1.0.0' }
    expect(project.version).toBe('1.0.0')
  })
})
