import api from './index'

export const authApi = {
  register(data) {
    return api.post('/auth/register', {
      email: data.email,
      username: data.username,
      password: data.password,
      confirm_password: data.confirmPassword
    })
  },

  login(email, password) {
    return api.post('/auth/login', `username=${encodeURIComponent(email)}&password=${encodeURIComponent(password)}`, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    })
  }
}
