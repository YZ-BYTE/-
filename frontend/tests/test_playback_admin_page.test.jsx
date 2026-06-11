import '@testing-library/jest-dom/vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import PlaybackAdmin from '../src/pages/PlaybackAdmin'

const playbackStatusMock = vi.fn()
const backfillMock = vi.fn()

vi.mock('../src/api/admin', () => ({
  adminApi: {
    getPlaybackStatus: (...args) => playbackStatusMock(...args),
    backfillPlaybackLinks: (...args) => backfillMock(...args),
  },
}))

describe('PlaybackAdmin page', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('shows playback status summary and triggers backfill', async () => {
    playbackStatusMock.mockResolvedValue({
      data: {
        data: {
          total_movies: 100,
          ready_movies: 7,
          missing_movies: 93,
        },
      },
    })
    backfillMock.mockResolvedValue({
      data: {
        data: {
          checked: 20,
          updated: 3,
          unresolved: 17,
        },
      },
    })

    render(<PlaybackAdmin />)

    await waitFor(() => {
      expect(screen.getByText('已补全 7 部')).toBeInTheDocument()
      expect(screen.getByText('待补全 93 部')).toBeInTheDocument()
    })

    fireEvent.click(screen.getByRole('button', { name: '批量补全播放页' }))

    await waitFor(() => {
      expect(screen.getByText('本次检查 20 部，新增补全 3 部')).toBeInTheDocument()
    })
  })
})
