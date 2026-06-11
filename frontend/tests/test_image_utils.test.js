import { describe, it, expect } from 'vitest'

import { getMoviePosterUrl } from '../src/utils/image'

describe('image utils', () => {
  it('builds local poster urls against backend port 8002', () => {
    expect(getMoviePosterUrl('/static/posters/demo.webp', null)).toBe('http://127.0.0.1:8002/static/posters/demo.webp')
  })

  it('builds proxied douban image urls against backend port 8002', () => {
    expect(getMoviePosterUrl(null, 'https://img1.doubanio.com/demo.webp')).toBe(
      'http://127.0.0.1:8002/api/proxy/image?url=https%3A%2F%2Fimg1.doubanio.com%2Fdemo.webp'
    )
  })
})
