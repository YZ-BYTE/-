import { historyApi } from '../api/history'
import { useAuth } from '../context/AuthContext'

export function useHistory() {
  const { user } = useAuth()

  const recordView = async (movieId) => {
    if (!user || !movieId) return
    await historyApi.recordView(movieId)
  }

  const recordSearchClick = async (movieId) => {
    if (!user || !movieId) return
    await historyApi.recordSearch(movieId)
  }

  return { recordView, recordSearchClick }
}
