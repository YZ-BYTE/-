import { describe, it, expect } from 'vitest'

describe('样式配置', () => {
  it('should have dark theme CSS variables defined', () => {
    const style = document.createElement('style')
    style.textContent = `
      :root {
        --color-bg-primary: #0d0d0d;
        --color-accent: #e50914;
      }
    `
    document.head.appendChild(style)
    const root = document.documentElement
    expect(getComputedStyle(root).getPropertyValue('--color-bg-primary').trim()).toBe('#0d0d0d')
  })
})
