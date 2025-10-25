import type { User } from '../types'

const API_URL = import.meta.env.VITE_BACKEND_URL

// -----------------------------
// Получение данных текущего пользователя
// -----------------------------
export async function getCurrentUser(): Promise<User> {
  const token = localStorage.getItem('token')
  if (!token) throw new Error('No auth token found')

  const res = await fetch(`${API_URL}/settings/me`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  if (!res.ok) throw new Error('Failed to fetch user')
  return res.json()
}

// -----------------------------
// Обновление email/password
// -----------------------------
export async function updateUser(data: { email?: string; password?: string }): Promise<User> {
  const token = localStorage.getItem('token')
  if (!token) throw new Error('No auth token found')

  const res = await fetch(`${API_URL}/settings/update`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify(data)
  })

  if (!res.ok) throw new Error('Failed to update user')
  return res.json()
}

// -----------------------------
// Привязка email/password к Telegram-аккаунту
// -----------------------------
export async function linkEmailToTelegram(data: { email: string; password: string; token: string }): Promise<{ access_token: string }> {
  const res = await fetch(`${API_URL}/settings/link-email`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })

  if (!res.ok) {
    const error = await res.json()
    throw new Error(error.detail || 'Failed to link email')
  }

  return res.json()
}
