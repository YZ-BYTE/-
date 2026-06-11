import '@testing-library/jest-dom/vitest'
import React from 'react'
import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { moviesApi } from '../src/api/movies'
import MovieDetail from '../src/pages/MovieDetail'

vi.mock('../src/api/movies', () => ({
  moviesApi: {
    getMovieDetail: vi.fn(),
    getSimilarMovies: vi.fn(),
    getMovieRating: vi.fn(),
    submitRating: vi.fn(),
  },
}))

vi.mock('../src/context/AuthContext', () => ({
  useAuth: () => ({ user: null }),
}))

vi.mock('../src/hooks/useFavorites', () => ({
  useFavorites: () => ({ favorited: false, loading: false, toggleFavorite: vi.fn() }),
}))

vi.mock('../src/hooks/useHistory', () => ({
  useHistory: () => ({ recordView: vi.fn() }),
}))

describe('MovieDetail playback', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    moviesApi.getSimilarMovies.mockResolvedValue({ data: { data: { items: [] } } })
  })

  function renderMovieDetail() {
    return render(
      <MemoryRouter initialEntries={['/movie/1']}>
        <Routes>
          <Route path="/movie/:id" element={<MovieDetail />} />
        </Routes>
      </MemoryRouter>
    )
  }

  it('shows full movie play button when movie has direct playback link', async () => {
    moviesApi.getMovieDetail.mockResolvedValue({
      data: {
        id: 1,
        title: 'Playable Movie',
        playback_url: 'https://licensed.example.com/movies/1',
        playback_platform: 'licensed_partner',
        playback_status: 'ready',
        is_playable: true,
      },
    })

    renderMovieDetail()

    await waitFor(() => {
      expect(screen.getByRole('link', { name: '播放全片' })).toHaveAttribute(
        'href',
        'https://licensed.example.com/movies/1'
      )
    })
  })

  it('shows official platform search links when movie has no direct playback link', async () => {
    moviesApi.getMovieDetail.mockResolvedValue({
      data: {
        id: 1,
        title: '盗梦空间',
        original_title: 'Inception',
        playback_url: null,
        playback_platform: null,
        playback_status: 'unavailable',
        is_playable: false,
      },
    })

    renderMovieDetail()

    await waitFor(() => {
      expect(screen.getByText('暂无直达播放页，可前往官方平台搜索')).toBeInTheDocument()
      expect(screen.getByRole('link', { name: '腾讯视频' })).toHaveAttribute(
        'href',
        'https://v.qq.com/x/search/?q=%E7%9B%97%E6%A2%A6%E7%A9%BA%E9%97%B4'
      )
      expect(screen.getByRole('link', { name: '哔哩哔哩' })).toHaveAttribute(
        'href',
        'https://search.bilibili.com/bangumi?keyword=%E7%9B%97%E6%A2%A6%E7%A9%BA%E9%97%B4'
      )
    })
  })
})
