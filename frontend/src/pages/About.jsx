function About() {
  return (
    <div className="about-page">
      <h1 className="page-title">关于项目</h1>
      <div className="about-card card">
        <h2>ScreenScore 电影发现平台</h2>
        <p>版本：1.0.0</p>
        <p>这是第一阶段的电影发现平台实现，覆盖浏览、搜索、评分、收藏和浏览历史等核心流程。</p>

        <h3>当前能力</h3>
        <ul>
          <li>浏览正在上映和即将上映电影</li>
          <li>按电影名、导演、演员搜索内容</li>
          <li>登录后提交评分、收藏影片</li>
          <li>在个人中心查看评分、收藏和浏览历史</li>
        </ul>

        <h3>技术栈</h3>
        <ul>
          <li>前端：React + Vite + React Router</li>
          <li>后端：FastAPI + SQLAlchemy</li>
          <li>数据库：SQLite，已预留 PostgreSQL 迁移支持</li>
        </ul>
      </div>
      <style>{`
        .about-card {
          padding: 32px;
          max-width: 720px;
        }
        .about-card h2 {
          font-size: 28px;
          margin-bottom: 16px;
        }
        .about-card p {
          color: var(--color-text-secondary);
          margin-bottom: 16px;
        }
        .about-card h3 {
          font-size: 20px;
          margin-top: 24px;
          margin-bottom: 12px;
        }
        .about-card ul {
          list-style: none;
          padding-left: 0;
        }
        .about-card li {
          padding: 8px 0;
          color: var(--color-text-secondary);
        }
        .about-card li::before {
          content: '•';
          color: var(--color-accent);
          margin-right: 8px;
        }
      `}</style>
    </div>
  )
}

export default About
