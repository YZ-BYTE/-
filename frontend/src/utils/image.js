const BACKEND_ORIGIN = 'http://127.0.0.1:8002'

export function getMoviePosterUrl(localPosterPath, url) {
  if (localPosterPath) {
    if (localPosterPath.startsWith('http://') || localPosterPath.startsWith('https://')) {
      return localPosterPath
    }
    return `${BACKEND_ORIGIN}${localPosterPath}`
  }

  if (!url) {
    return null
  }

  if (url.includes('doubanio.com') || url.includes('douban.com')) {
    return `${BACKEND_ORIGIN}/api/proxy/image?url=${encodeURIComponent(url)}`
  }
  return url
}
