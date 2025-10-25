import { useState } from 'react'
import AuthLayout from '@/components/AuthLayout'
import { useAuth } from '@/hooks/useAuth'

const Register = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState<{ text: string; type: 'error' | 'success' } | null>(null)

  const { loading, handleRegister } = useAuth()

  // -----------------------------
  // Валидация email
  // -----------------------------
  const isValidEmail = (email: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)

  const onRegister = async () => {
    setMessage(null)
    try {
      await handleRegister(email, password)
      setMessage({ text: 'Регистрация успешна! Вы вошли.', type: 'success' })
    } catch {
      setMessage({ text: 'Ошибка регистрации', type: 'error' })
    }
  }

  // -----------------------------
  // Проверка доступности кнопки "Зарегистрироваться"
  // -----------------------------
  const isRegisterDisabled = !email || !password || !isValidEmail(email) || loading

  return (
    <AuthLayout className="auth-container">
      <h1 className="text-3xl font-bold mb-6 text-center text-gray-800 dark:text-gray-200">Регистрация</h1>

      {message && (
        <div
          className={`mb-3 p-3 rounded ${
            message.type === 'error' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
          }`}
        >
          {message.text}
        </div>
      )}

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
        onClick={onRegister}
        disabled={isRegisterDisabled}
      >
        {loading ? 'Регистрируем...' : 'Зарегистрироваться'}
      </button>

      <p className="mt-6 text-center text-gray-700 dark:text-gray-300">
        Уже есть аккаунт? <a href="/login" className="text-primary hover:underline">Войти</a>
      </p>
    </AuthLayout>
  )
}

export default Register
