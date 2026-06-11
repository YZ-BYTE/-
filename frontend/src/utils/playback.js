function encodeQuery(text) {
  return encodeURIComponent((text || '').trim())
}

export function getOfficialPlaybackSearchLinks(movie) {
  const primaryQuery = movie?.title || movie?.original_title || ''
  const query = encodeQuery(primaryQuery)

  if (!query) {
    return []
  }

  return [
    {
      label: '腾讯视频',
      href: `https://v.qq.com/x/search/?q=${query}`,
    },
    {
      label: '爱奇艺',
      href: `https://so.iqiyi.com/so/q_${query}`,
    },
    {
      label: '优酷',
      href: `https://so.youku.com/search_video/q_${query}`,
    },
    {
      label: '哔哩哔哩',
      href: `https://search.bilibili.com/bangumi?keyword=${query}`,
    },
  ]
}
