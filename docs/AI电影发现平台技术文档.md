# AI电影发现平台技术文档

## 1. 文档目标

本文档用于统一当前项目的技术认知，并给出从“电影评分网站”升级到“适合写入简历的 AI 电影发现平台”的实现方案。

项目建议名称：

- 中文：基于 LLM 与语义检索的个性化电影发现平台
- 英文：CineMatch / FilmFinder / MovieMuse

项目当前已经具备前后端分离、用户认证、电影列表、电影详情、评分、数据抓取等能力，适合在现有基础上继续迭代，而不是推倒重来。

## 2. 项目定位

### 2.1 当前版本定位

当前项目本质上是一个电影评分与浏览系统，核心能力包括：

- 用户注册、登录、个人信息管理
- 电影列表、详情、搜索
- 用户评分
- 基于豆瓣和猫眼的数据抓取

### 2.2 升级后定位

建议将项目升级为：

`一个支持自然语言找电影、个性化推荐、推荐理由生成的 AI 电影发现平台`

升级后的项目目标不是简单展示电影，而是解决用户“我想看什么”的决策问题。

示例查询：

- 想看节奏快、不压抑、适合周末晚上的悬疑片
- 想找类似《星际穿越》的高分科幻电影
- 适合和家人一起看的轻松电影

## 3. 业务目标

### 3.1 用户价值

- 降低用户选片成本
- 提供比关键词搜索更自然的找片方式
- 给出可解释的推荐理由，而不只是电影列表

### 3.2 简历价值

该项目适合在简历中体现以下能力：

- 前后端一体化开发
- 用户系统与权限控制
- 数据采集与清洗
- 检索系统设计
- LLM 集成与 Prompt 设计
- 向量检索与推荐解释生成

## 4. 当前项目技术现状

### 4.1 前端现状

当前前端技术栈：

- `React 18`
- `Vite`
- `React Router v6`
- `Axios`
- `Vitest`

当前主要页面：

- `/` 首页
- `/login` 登录页
- `/register` 注册页
- `/about` 关于页
- `/movie/:id` 电影详情页
- `/profile` 个人中心页

当前主要前端模块：

- `src/context/AuthContext.jsx`：登录态管理
- `src/api/auth.js`：认证接口封装
- `src/api/movies.js`：电影接口封装
- `src/components/ProtectedRoute.jsx`：鉴权路由

### 4.2 后端现状

当前后端技术栈：

- `Python`
- `FastAPI`
- `SQLAlchemy`
- `Pydantic`
- `SQLite`
- `python-jose`
- `passlib + bcrypt`
- `requests + BeautifulSoup`

当前主要路由：

- `/api/auth`
- `/api/users`
- `/api/movies`
- `/api/proxy`

当前主要后端模块：

- `app/main.py`：应用入口和路由注册
- `app/database.py`：数据库连接
- `app/models.py`：ORM 模型
- `app/schemas.py`：请求响应模型
- `app/services/auth.py`：认证服务
- `app/services/spider.py`：电影抓取服务
- `app/utils/security.py`：JWT 与用户鉴权

### 4.3 当前数据模型

当前核心表：

- `users`
- `movies`
- `ratings`

当前模型说明：

- `users`：邮箱、用户名、密码哈希、创建时间
- `movies`：豆瓣/猫眼来源 ID、标题、海报、导演、演员、年份、评分、来源、上映时间
- `ratings`：用户对电影的评分，`user_id + movie_id` 唯一

### 4.4 当前接口能力

认证相关：

- `POST /api/auth/register`
- `POST /api/auth/login`

用户相关：

- `GET /api/users/me`
- `PUT /api/users/me`
- `GET /api/users/ratings`

电影相关：

- `GET /api/movies`
- `GET /api/movies/now-playing`
- `GET /api/movies/coming-soon`
- `GET /api/movies/search`
- `GET /api/movies/{id}`
- `GET /api/movies/{id}/rating`
- `POST /api/movies/{id}/rating`

## 5. 当前项目存在的问题

虽然当前项目已经能跑通基础链路，但如果目标是“写进简历”，仍存在明显短板：

### 5.1 产品层面

- 仍然偏传统电影网站，差异化不强
- 搜索能力主要是标题模糊匹配，无法处理用户模糊意图
- 没有真正的个性化推荐闭环

### 5.2 架构层面

- 数据库仍是 `SQLite`，适合本地开发，不适合后续扩展
- 电影详情字段较少，缺少标签、简介、类型、地区、语言等推荐特征
- 抓取、入库、推荐、搜索之间尚未形成稳定的数据流水线

### 5.3 AI 能力层面

- 当前没有 LLM 参与搜索理解
- 当前没有 embedding 或向量召回
- 当前没有推荐理由生成和用户画像建模

## 6. 升级目标

建议分两步升级，不要一次性做满。

### 6.1 第一阶段：把项目升级成完整产品

目标：

- 稳定用户系统
- 补全电影数据结构
- 做好搜索、收藏、评分、历史记录
- 完成更完整的前后端链路

### 6.2 第二阶段：加入 AI 能力

目标：

- 自然语言搜索
- 向量检索
- 个性化推荐
- 推荐理由生成
- 用户偏好画像

## 7. 升级后的目标架构

升级后建议采用如下结构：

```text
Frontend (React / Next.js)
    |
    v
API Layer (FastAPI / BFF)
    |
    +-- Auth & User Service
    +-- Movie Service
    +-- Search & Recommendation Service
    +-- Data Ingestion Service
    |
    +-- PostgreSQL
    +-- Vector Store (pgvector)
    +-- LLM / Embedding API
```

说明：

- 保留 `FastAPI` 是可行的，和现有代码兼容度最高
- 数据库建议从 `SQLite` 升级到 `PostgreSQL`
- 向量能力建议优先用 `pgvector`
- 前端如果时间有限，可以继续保留 React + Vite，不必强制切 Next.js

## 8. 升级后的功能设计

### 8.1 MVP 功能

必须优先完成的能力：

- 用户注册、登录、个人信息管理
- 电影列表、详情、分类浏览
- 收藏、评分、观影状态
- 基础搜索
- 自然语言搜索
- 相似电影推荐
- 推荐理由生成

### 8.2 加分功能

简历强化能力：

- 用户偏好画像
- 评论摘要
- 榜单系统
- 多轮推荐助手
- 搜索历史与推荐转化埋点
- 管理后台

## 9. 升级后的模块拆分

### 9.1 用户模块

职责：

- 注册登录
- JWT 鉴权
- 个人资料
- 收藏、评分、浏览历史
- 用户偏好画像

建议新增表：

- `favorites`
- `watch_history`
- `user_preferences`

### 9.2 电影数据模块

职责：

- 电影基础信息存储
- 标签、类型、地区、上映时间等元数据维护
- 海报与外部来源映射

建议新增字段或表：

- `overview`
- `genres`
- `movie_genres`
- `country`
- `language`
- `runtime`
- `tags`

### 9.3 数据采集模块

职责：

- 从豆瓣、猫眼、TMDb 等来源拉取数据
- 标准化字段
- 去重
- 补齐缺失信息
- 批量入库

建议改造方向：

- 将抓取逻辑与接口请求解耦
- 提供独立脚本或任务入口
- 支持定时更新

### 9.4 搜索模块

职责：

- 标题关键词搜索
- 条件过滤搜索
- 自然语言搜索

升级策略：

- 先保留现有标题搜索
- 再增加自然语言到结构化条件解析
- 最后加入 embedding 召回

### 9.5 推荐模块

职责：

- 热门推荐
- 相似电影推荐
- 个性化推荐
- 推荐理由生成

推荐策略建议：

- 初期：规则排序 + 标签相似度
- 中期：用户行为权重 + embedding 相似度
- 后期：LLM 解释层

## 10. 升级后的数据库设计建议

建议的核心表如下：

### 10.1 用户域

- `users`
- `favorites`
- `ratings`
- `watch_history`
- `user_preferences`
- `search_logs`

### 10.2 电影域

- `movies`
- `genres`
- `movie_genres`
- `movie_tags`
- `movie_embeddings`

### 10.3 推荐域

- `recommendation_logs`
- `movie_similarities`

### 10.4 关键表设计建议

`movies`

- `id`
- `external_id`
- `source`
- `title`
- `original_title`
- `overview`
- `poster_url`
- `director`
- `actors`
- `year`
- `release_date`
- `runtime`
- `country`
- `language`
- `douban_rating`
- `tmdb_rating`
- `created_at`
- `updated_at`

`favorites`

- `id`
- `user_id`
- `movie_id`
- `created_at`

`watch_history`

- `id`
- `user_id`
- `movie_id`
- `action_type`
- `created_at`

`movie_embeddings`

- `id`
- `movie_id`
- `embedding`
- `content_version`
- `created_at`

## 11. AI 能力设计

### 11.1 自然语言搜索

输入：

- 用户的一句自然语言需求

处理流程：

1. LLM 解析查询意图
2. 输出结构化条件
3. 执行元数据过滤
4. 结合 embedding 召回候选电影
5. 返回排序后的结果

示例结构化结果：

```json
{
  "genres": ["悬疑", "剧情"],
  "mood": "轻松",
  "pace": "快",
  "exclude": ["压抑", "恐怖"],
  "audience": "周末观影"
}
```

### 11.2 推荐理由生成

输入：

- 用户查询
- 用户画像
- 候选电影信息

输出：

- 1 到 3 句简洁推荐理由

示例：

- 这部电影节奏紧凑，悬疑感强，但整体氛围不会过于压抑，适合你当前的观影偏好。

### 11.3 用户偏好画像

可基于以下信号构建：

- 收藏
- 评分
- 浏览时长
- 点击行为
- 搜索历史

输出示例：

- 偏好类型：科幻、悬疑、剧情
- 偏好年代：1990-2015
- 偏好节奏：中快节奏
- 偏好情绪：不压抑、偏思考型

## 12. API 设计建议

在现有 API 基础上，建议新增以下接口：

### 12.1 用户行为

- `POST /api/favorites/{movie_id}`
- `DELETE /api/favorites/{movie_id}`
- `GET /api/favorites`
- `POST /api/history`

### 12.2 AI 搜索与推荐

- `POST /api/ai/search`
- `GET /api/recommendations/home`
- `GET /api/recommendations/similar/{movie_id}`
- `GET /api/recommendations/for-you`

### 12.3 管理与数据同步

- `POST /api/admin/movies/import`
- `POST /api/admin/movies/reindex`
- `GET /api/admin/jobs`

### 12.4 示例接口：AI 搜索

请求：

```json
{
  "query": "想看节奏快、不烧脑、适合晚上放松的电影"
}
```

响应：

```json
{
  "parsed_query": {
    "pace": "fast",
    "complexity": "low",
    "mood": "relaxed"
  },
  "results": [
    {
      "movie_id": 12,
      "title": "电影名",
      "reason": "节奏轻快，观影门槛低，整体氛围轻松。"
    }
  ]
}
```

## 13. 前端设计建议

### 13.1 页面规划

建议页面至少包含：

- 首页
- 搜索页
- AI 推荐页
- 电影详情页
- 登录/注册页
- 个人中心页
- 管理后台页

### 13.2 首页模块

- 热门电影
- 正在热映
- 即将上映
- 今日推荐
- AI 搜索入口

### 13.3 个人中心模块

- 我的收藏
- 我的评分
- 观影历史
- 偏好画像

### 13.4 电影详情页模块

- 海报与基础信息
- 评分信息
- 标签与类型
- 相似电影
- AI 推荐理由

## 14. 技术选型建议

### 14.1 保守升级方案

适合你当前项目继续演进：

- 前端：`React + Vite + React Router`
- 后端：`FastAPI`
- 数据库：`PostgreSQL`
- ORM：`SQLAlchemy`
- 向量：`pgvector`
- AI：`OpenAI API`

优点：

- 改造成本低
- 与现有代码兼容
- 交付速度快

### 14.2 简历展示优先方案

如果你想让技术栈更现代：

- 前端：`Next.js + TypeScript`
- 后端：`FastAPI`
- 数据库：`PostgreSQL`
- ORM：`Prisma` 或继续 `SQLAlchemy`
- 向量：`pgvector`
- AI：`OpenAI API`

缺点：

- 重构成本更高
- 周期更长

结论：

当前项目更适合走保守升级方案，先把产品和 AI 主链路做出来。

## 15. 开发路线建议

### 15.1 第一周

- 梳理当前代码结构
- 补全文档
- 迁移数据库到 PostgreSQL
- 新增收藏、历史、偏好相关表
- 重构电影数据导入逻辑

### 15.2 第二周

- 完成收藏、历史、偏好画像接口
- 优化搜索页与详情页
- 增加首页推荐模块
- 完成基础日志记录

### 15.3 第三周

- 接入 embedding
- 建立电影向量索引
- 完成 AI 搜索接口
- 实现推荐理由生成

### 15.4 第四周

- 优化排序策略
- 增加相似电影推荐
- 增加埋点与结果评估
- 部署并准备项目截图与简历描述

## 16. 简历写法建议

项目名称建议：

`AI 电影发现平台`

项目描述建议：

- 设计并实现一个基于 `FastAPI + React` 的电影发现平台，支持电影浏览、搜索、评分、收藏与用户个人中心等核心功能。
- 基于豆瓣、猫眼等来源构建电影数据采集与清洗流程，完成电影元数据入库、去重与更新。
- 在传统标题搜索基础上扩展自然语言搜索与推荐能力，结合 `LLM + embedding + metadata filtering` 返回个性化推荐结果。
- 基于用户评分、收藏与浏览历史构建偏好画像，并生成可解释的推荐理由，提升推荐结果的相关性与可读性。

## 17. 当前代码与升级方向对应关系

当前已有能力与可复用模块：

- 用户认证：可直接保留
- JWT 鉴权：可直接保留
- 电影列表与详情接口：可扩展保留
- 评分系统：可保留并作为用户画像输入
- 抓取服务：可保留，但建议改造成独立同步任务

需要重点改造的部分：

- 数据库结构
- 搜索能力
- 前端信息架构
- 推荐模块
- AI 接口层

## 18. 结论

这个项目不应该继续停留在“电影评分网站”层面。最合理的升级方向是把它做成一个以“找电影”和“解释推荐”为核心的 AI 产品。

短期内建议先完成：

1. 收藏与历史记录
2. PostgreSQL 迁移
3. 电影元数据扩展
4. AI 搜索接口
5. 推荐理由生成

只要这五项落地，这个项目就已经具备明显的简历竞争力。
