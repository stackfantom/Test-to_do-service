import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import * as api from '@/api/auth'

interface User {
  user_id: number
  email?: string
  username?: string
}

export const useAuth = () => {
  const navigate = useNavigate()
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  // -----------------------------
  // Инициализация при загрузке (берем токен из localStorage)
  // -----------------------------
  useEffect(() => {
    const savedToken = localStorage.getItem('token')
    if (savedToken) {
      setToken(savedToken)
    }
  }, [])

  // -----------------------------
  // Сохранение токена
  // -----------------------------
  const saveToken = (t: string, userData: User) => {
    localStorage.setItem('token', t)
    setToken(t)
    setUser(userData)
  }

  // -----------------------------
  // Логин по email/password
  // -----------------------------
  const handleLogin = async (email: string, password: string) => {
    setLoading(true)
    try {
      const data = await api.login({ email, password })
      saveToken(data.access_token, { user_id: data.user_id, email: data.email })
      navigate('/dashboard')
    } finally {
      setLoading(false)
    }
  }

  // -----------------------------
  // Регистрация
  // -----------------------------
  const handleRegister = async (email: string, password: string) => {
    setLoading(true)
    try {
      const data = await api.register({ email, password })
      saveToken(data.access_token, { user_id: data.user_id, email: data.email })
      navigate('/dashboard')
    } finally {
      setLoading(false)
    }
  }

  // -----------------------------
  // Telegram login
  // -----------------------------
  const startTelegramLogin = async (telegramToken: string) => {
    setLoading(true)
    try {
      const data = await api.confirmTelegram(telegramToken)
      saveToken(data.access_token, { user_id: data.user_id, username: data.username })
      navigate('/dashboard')
    } finally {
      setLoading(false)
    }
  }

  // -----------------------------
  // Logout
  // -----------------------------
  const logout = () => {
    localStorage.removeItem('token')
    setToken(null)
    setUser(null)
    navigate('/login')
  }

  return {
    user,
    token,
    loading,
    handleLogin,
    handleRegister,
    startTelegramLogin,
    logout,
  }
}
