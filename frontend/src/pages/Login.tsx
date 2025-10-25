import { useState } from 'react'
import AuthLayout from '@/components/AuthLayout'
import { useAuth } from '@/hooks/useAuth'

const Login = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState<{ text: string; type: 'error' | 'success' } | null>(null)
  const [telegramToken, setTelegramToken] = useState<string>('')
  const [isTelegramLogin, setIsTelegramLogin] = useState(false)

  const { loading, handleLogin, startTelegramLogin } = useAuth()

  // -----------------------------
  // Валидация email
  // -----------------------------
  const isValidEmail = (email: string) => {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)
  }

  const onLogin = async () => {
    setMessage(null)
    try {
      await handleLogin(email, password)
      setMessage({ text: 'Успешный вход!', type: 'success' })
    } catch {
      setMessage({ text: 'Ошибка входа', type: 'error' })
    }
  }

  const onTelegramLogin = () => {
    setMessage(null)
    const botUrl = import.meta.env.VITE_BOT_URL
    if (botUrl) {
      window.open(`https://t.me/${botUrl}?start=${email || 'user'}`, '_blank')
      setIsTelegramLogin(true)
    } else {
      setMessage({ text: 'Ошибка: URL бота не найден', type: 'error' })
    }
  }

  const onSubmitTelegramToken = async () => {
    setMessage(null)
    try {
      await startTelegramLogin(telegramToken)
      setMessage({ text: 'Успешный вход через Telegram!', type: 'success' })
    } catch {
      setMessage({ text: 'Ошибка входа через Telegram', type: 'error' })
    }
  }

  // -----------------------------
  // Проверка доступности кнопки "Войти"
  // -----------------------------
  const isLoginDisabled = !email || !password || !isValidEmail(email) || loading

  return (
    <AuthLayout className="auth-container">
      <h1 className="text-3xl font-bold mb-6 text-center text-gray-800 dark:text-gray-200">Вход</h1>

      {message && (
        <div
          className={`mb-3 p-3 rounded ${
            message.type === 'error' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
          }`}
        >
          {message.text}
        </div>
      )}

      {!isTelegramLogin && (
        <>
          <input
            type="email"
            placeholder="Email"
            className="border p-3 w-full mb-3 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary transition"
            value={email}
            onChange={e => setEmail(e.target.value)}
          />
          <input
            type="password"
            placeholder="Пароль"
            className="border p-3 w-full mb-5 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary transition"
            value={password}
            onChange={e => setPassword(e.target.value)}
          />

          <button
            className="bg-primary hover:bg-indigo-600 text-white w-full p-3 rounded-xl mb-3 shadow-lg transition disabled:opacity-50"
            onClick={onLogin}
            disabled={isLoginDisabled}
          >
            {loading ? 'Входим...' : 'Войти'}
          </button>

          <button
            className="bg-secondary hover:bg-green-600 text-white w-full p-3 rounded-xl shadow-lg transition"
            onClick={onTelegramLogin}
            disabled={loading}
          >
            {loading ? 'Обрабатываем...' : 'Войти через Telegram'}
          </button>
        </>
      )}

      {isTelegramLogin && (
        <>
          <p className="text-center text-gray-700 dark:text-gray-300 mb-4">
            Пожалуйста, введите токен, полученный через Telegram.
          </p>
          <input
            type="text"
            placeholder="Токен"
            className="border p-3 w-full mb-3 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary transition"
            value={telegramToken}
            onChange={e => setTelegramToken(e.target.value)}
          />
          <button
            className="bg-primary hover:bg-indigo-600 text-white w-full p-3 rounded-xl mb-3 shadow-lg transition disabled:opacity-50"
            onClick={onSubmitTelegramToken}
            disabled={loading || !telegramToken}
          >
            {loading ? 'Проверяем...' : 'Войти через Telegram'}
          </button>
        </>
      )}

      <p className="mt-6 text-center text-gray-700 dark:text-gray-300">
        Нет аккаунта? <a href="/register" className="text-primary hover:underline">Зарегистрироваться</a>
      </p>
    </AuthLayout>
  )
}

export default Login
