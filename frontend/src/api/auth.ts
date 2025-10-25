import axios from 'axios'

const API = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

// -----------------------------
// Интерфейсы
// -----------------------------
export interface RegisterRequest {
  email: string
  password: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface TelegramLinkResponse {
  link: string
  one_time_token: string
  login_id: string
}

export interface TelegramConfirmRequest {
  token: string
  telegram_id: number
}

export interface AuthResponse {
  user_id: number
  email: string
  access_token: string
  telegram_link?: string
}

// -----------------------------
// Регистрация
export const register = async (data: RegisterRequest): Promise<AuthResponse> => {
  const res = await axios.post(`${API}/auth/register`, data)
  return res.data
}

// -----------------------------
// Логин
export const login = async (data: LoginRequest): Promise<AuthResponse> => {
  const res = await axios.post(`${API}/auth/login`, data)
  return res.data
}

// -----------------------------
// Генерация постоянного токена для бота (через telegram_id)
export const generatePermanentToken = async (telegram_id: number): Promise<string> => {
  const res = await axios.post(`${API}/auth/token/permanent`, { telegram_id })
  return res.data.token
}

// -----------------------------
// Генерация одноразового токена для сайта
export const generateOneTimeToken = async (user_id: number): Promise<{ one_time_token: string; expires_at: string }> => {
  const res = await axios.post(`${API}/auth/token/one-time`, { user_id })
  return res.data
}

// -----------------------------
// Генерация ссылки для Telegram (новая)
export const getTelegramLink = async (user_id: number, username?: string) => {
  const res = await axios.post(`${API}/auth/telegram-login`, { user_id, username })
  return res.data
}

// -----------------------------
// Подтверждение привязки Telegram (новая)
export const confirmTelegram = async (token: string) => {
  const res = await axios.post(`${API}/auth/telegram-login`, { token })
  return res.data
}

// -----------------------------
// Получить токен пользователя из бота (пуллинг для Telegram Login)
// -----------------------------
export const getBotToken = async (login_id: string) => {
  const res = await axios.get(`${API}/pull/token/${login_id}`)
  return res.data
}

// Метод для верификации токена от Telegram
export const verifyTelegramToken = async (token: string) => {
  const response = await axios.post('/api/telegram/verify', { token })
  return response.data
}