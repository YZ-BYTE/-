/* @vitest-environment jsdom */
import '@testing-library/jest-dom/vitest'
import React from 'react'
import { render, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import Home from '../src/pages/Home'
import { moviesApi } from '../src/api/movies'

vi.mock('../src/api/movies', () => ({
  moviesApi: {
    getNowPlaying: vi.fn(),
    getComingSoon: vi.fn(),
    getHomeSections: vi.fn(),
    getForYouRecommendations: vi.fn(),
    refreshMovies: vi.fn(),
  },
}))

vi.mock('../src/context/AuthContext', () => ({
  useAuth: () => ({ user: null }),
}))

const HOME_CACHE_KEY = 'home_page_cache_v2'

function createMoviesResponse(title) {
  return [{ id: 1, title }]
}

function renderHome() {
  return render(
    <MemoryRouter>
      <Home />
    </MemoryRouter>
  )
}

describe('Home cache ttl', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    sessionStorage.clear()

    moviesApi.getNowPlaying.mockResolvedValue({ data: createMoviesResponse('Now Playing') })
    moviesApi.getComingSoon.mockResolvedValue({ data: createMoviesResponse('Coming Soon') })
    moviesApi.getHomeSections.mockResolvedValue({
      data: { data: { popular_recommendations: [], recent_high_rated: [] } },
    })
    moviesApi.getForYouRecommendations.mockResolvedValue({ data: { data: { items: [] } } })
  })

  it('uses fresh session cache without fetching home movie lists again', async () => {
    sessionStorage.setItem(
      HOME_CACHE_KEY,
      JSON.stringify({
        savedAt: Date.now(),
        data: {
          nowPlayingMovies: createMoviesResponse('Cached Now Playing'),
          comingSoonMovies: createMoviesResponse('Cached Coming Soon'),
          sections: { popular_recommendations: [], recent_high_rated: [] },
        },
      })
    )

    renderHome()

    await waitFor(() => {
      expect(moviesApi.getForYouRecommendations).toHaveBeenCalled()
    })

    expect(moviesApi.getNowPlaying).not.toHaveBeenCalled()
    expect(moviesApi.getComingSoon).not.toHaveBeenCalled()
    expect(moviesApi.getHomeSections).not.toHaveBeenCalled()
  })

  it('ignores expired session cache and fetches fresh home movie lists', async () => {
    sessionStorage.setItem(
      HOME_CACHE_KEY,
      JSON.stringify({
        savedAt: Date.now() - 6 * 60 * 1000,
        data: {
          nowPlayingMovies: createMoviesResponse('Stale Now Playing'),
          comingSoonMovies: createMoviesResponse('Stale Coming Soon'),
          sections: { popular_recommendations: [], recent_high_rated: [] },
        },
      })
    )

    renderHome()

    await waitFor(() => {
      expect(moviesApi.getNowPlaying).toHaveBeenCalledWith(1)
    })

    expect(moviesApi.getComingSoon).toHaveBeenCalledWith(1)
    expect(moviesApi.getHomeSections).toHaveBeenCalled()
  })
})
