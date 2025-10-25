import { useState, useEffect } from 'react'
import type { User } from '@/types'

interface UpdateUserData {
  email?: string
  password?: string
}

interface UseSettingsReturn {
  user: User | null
  loading: boolean
  message: string | null
  getUser: () => Promise<void>
  updateUser: (data: UpdateUserData) => Promise<void>
  linkTelegram: () => Promise<void>
  setMessage: (msg: string | null) => void
}

export const useSettings = (token: string | null): UseSettingsReturn => {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState<string | null>(null)

  const getUser = async () => {
    if (!token) return
    setLoading(true)
    try {
      const res = await fetch(`${import.meta.env.VITE_BACKEND_URL}/settings/me`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (!res.ok) throw new Error('Ошибка получения данных')
      const data: User = await res.json()
      setUser(data)
    } catch (err: unknown) {
      if (err instanceof Error) setMessage(err.message)
      else setMessage('Ошибка получения данных')
    } finally {
      setLoading(false)
    }
  }

  const updateUser = async (data: UpdateUserData) => {
    if (!token) return
    setLoading(true)
    setMessage(null)
    try {
      const res = await fetch(`${import.meta.env.VITE_BACKEND_URL}/settings/update`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify(data)
      })
      if (!res.ok) throw new Error('Ошибка обновления данных')
      const updated: Partial<User> = await res.json()
      setUser(prev => prev ? { ...prev, ...updated } : prev)
      setMessage('Данные обновлены')
    } catch (err: unknown) {
      if (err instanceof Error) setMessage(err.message)
      else setMessage('Ошибка обновления')
    } finally {
      setLoading(false)
    }
  }

  const linkTelegram = async () => {
    if (!token) return
    setLoading(true)
    setMessage(null)
    try {
      const res = await fetch(`${import.meta.env.VITE_BACKEND_URL}/settings/link-telegram`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        }
      })
      if (!res.ok) throw new Error('Ошибка привязки Telegram')
      const data: { link: string } = await res.json()
      window.open(data.link, '_blank')
    } catch (err: unknown) {
      if (err instanceof Error) setMessage(err.message)
      else setMessage('Ошибка привязки Telegram')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (token) getUser()
  }, [token])

  return { user, loading, message, getUser, updateUser, linkTelegram, setMessage }
}
