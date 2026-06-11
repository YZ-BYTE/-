import { useEffect, useState } from 'react'
import { favoritesApi } from '../api/favorites'
import { useAuth } from '../context/AuthContext'

export function useFavorites(movieId) {
  const { user } = useAuth()
  const [favorited, setFavorited] = useState(false)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!user || !movieId) {
      setFavorited(false)
      return
    }

    let active = true
    favoritesApi.getFavoriteStatus(movieId)
      .then((response) => {
        if (active) {
          setFavorited(Boolean(response.data?.data?.favorited))
        }
      })
      .catch(() => {
        if (active) {
          setFavorited(false)
        }
      })

    return () => {
      active = false
    }
  }, [movieId, user])

  const toggleFavorite = async () => {
    if (!user || !movieId || loading) {
      return favorited
    }

    setLoading(true)
    try {
      if (favorited) {
        await favoritesApi.removeFavorite(movieId)
        setFavorited(false)
        return false
      }

      await favoritesApi.addFavorite(movieId)
      setFavorited(true)
      return true
    } finally {
      setLoading(false)
    }
  }

  return { favorited, loading, toggleFavorite }
}
