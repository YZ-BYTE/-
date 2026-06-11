import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('../src/api/movies', () => ({
  moviesApi: {
    aiSearchMovies: vi.fn(),
    searchMovies: vi.fn(),
  },
}))

vi.mock('../src/hooks/useHistory', () => ({
  useHistory: () => ({
    recordSearchClick: vi.fn().mockResolvedValue(undefined),
  }),
}))

vi.mock('../src/components/MovieCard', () => ({
  default: ({ movie }) => <div>{movie.title}</div>,
}))

import { moviesApi } from '../src/api/movies'
import Search from '../src/pages/Search'

describe('Search AI status panel', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('shows the backend fallback reason when the AI client is unavailable', async () => {
    moviesApi.aiSearchMovies.mockResolvedValue({
      data: {
        data: {
          results: [],
          meta: { page: 1, limit: 10, total: 0 },
          openai_used: false,
          parsing_provider: 'local_rules',
          retrieval_provider: 'ai_curated_unavailable',
          retrieval_fallback_reason: 'no_ai_client',
          parsed_query: {
            understanding_summary: '用户想找邓超演的喜剧片',
            genres: ['喜剧'],
          },
        },
      },
    })

    render(
      <MemoryRouter initialEntries={['/search?q=%E9%82%93%E8%B6%85%E6%BC%94%E7%9A%84%E5%96%9C%E5%89%A7%E7%94%B5%E5%BD%B1&mode=ai']}>
        <Routes>
          <Route path="/search" element={<Search />} />
        </Routes>
      </MemoryRouter>
    )

    await waitFor(() => {
      expect(moviesApi.aiSearchMovies).toHaveBeenCalled()
    })

    expect(screen.getByText('AI 当前不可用，未生成影片列表')).toBeTruthy()
    expect(screen.getByText('当前没有可用的 AI 客户端配置')).toBeTruthy()
  })

  it('shows a timeout-specific message when AI curation times out', async () => {
    moviesApi.aiSearchMovies.mockResolvedValue({
      data: {
        data: {
          results: [],
          meta: { page: 1, limit: 10, total: 0 },
          openai_used: true,
          parsing_provider: 'doubao',
          retrieval_provider: 'ai_curated_unavailable',
          retrieval_fallback_reason: 'ai_timeout',
          parsed_query: {
            understanding_summary: '用户想找节奏轻快的悬疑片',
            genres: ['悬疑'],
          },
        },
      },
    })

    render(
      <MemoryRouter initialEntries={['/search?q=%E6%82%AC%E7%96%91%E7%89%87&mode=ai']}>
        <Routes>
          <Route path="/search" element={<Search />} />
        </Routes>
      </MemoryRouter>
    )

    await waitFor(() => {
      expect(moviesApi.aiSearchMovies).toHaveBeenCalled()
    })

    expect(screen.getByText('AI 请求超时，请稍后重试')).toBeTruthy()
  })

  it('renders direct AI movie information when no local movie id exists', async () => {
    moviesApi.aiSearchMovies.mockResolvedValue({
      data: {
        data: {
          results: [
            {
              movie: {
                id: null,
                title: 'AI Named Movie',
                year: 2024,
                director: 'AI Director',
                source: 'ai',
              },
              reason: 'Returned directly by AI.',
            },
          ],
          meta: { page: 1, limit: 10, total: 1 },
          openai_used: true,
          parsing_provider: 'doubao',
          retrieval_provider: 'ai_curated_direct',
          retrieval_fallback_reason: null,
          query_summary: 'AI selected movies directly.',
        },
      },
    })

    render(
      <MemoryRouter initialEntries={['/search?q=anything&mode=ai']}>
        <Routes>
          <Route path="/search" element={<Search />} />
        </Routes>
      </MemoryRouter>
    )

    await waitFor(() => {
      expect(moviesApi.aiSearchMovies).toHaveBeenCalled()
    })

    expect(screen.getByText('AI Named Movie')).toBeTruthy()
    expect(screen.getByText('Returned directly by AI.')).toBeTruthy()
    expect(screen.getByText('AI 已选片，缺失影片直接使用 AI 信息展示')).toBeTruthy()
  })

  it('shows the backend error message when the AI search request fails', async () => {
    moviesApi.aiSearchMovies.mockRejectedValue({
      response: {
        status: 500,
        data: {
          detail: 'AI service temporarily unavailable',
        },
      },
      message: 'Request failed with status code 500',
    })

    render(
      <MemoryRouter initialEntries={['/search?q=%E9%82%93%E8%B6%85&mode=ai']}>
        <Routes>
          <Route path="/search" element={<Search />} />
        </Routes>
      </MemoryRouter>
    )

    await waitFor(() => {
      expect(screen.getByText('AI 找电影失败：AI service temporarily unavailable')).toBeTruthy()
    })
  })
})
