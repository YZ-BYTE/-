# AI 直接选片 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the current AI search retrieval strategy with AI-curated movie selection that returns `title + year/director`, then resolve each recommendation into real site movies through local matching and remote backfill.

**Architecture:** Add a dedicated AI curation service that produces a structured movie candidate list, then introduce a resolver service that maps each candidate to a local `Movie` or backfills it from remote sources. Keep `/api/ai/search` and the frontend page stable while simplifying the returned status model around the new `ai_curated` retrieval path.

**Tech Stack:** FastAPI, SQLAlchemy, Pydantic, pytest, existing OpenAI-compatible client, existing spider/sync services, React

---
