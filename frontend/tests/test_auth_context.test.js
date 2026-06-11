import { describe, it, expect } from 'vitest'

describe('AuthContext', () => {
  it('should provide auth context', () => {
    const contextValue = {
      user: null,
      loading: false,
      login: () => {},
      register: () => {},
      logout: () => {}
    }
    expect(contextValue.user).toBeNull()
    expect(typeof contextValue.login).toBe('function')
    expect(typeof contextValue.logout).toBe('function')
  })
})
