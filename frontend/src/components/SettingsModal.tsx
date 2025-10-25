import { useState, useEffect } from 'react'
import { useSettings } from '@/hooks/useSettings'
import { useAuth } from '@/hooks/useAuth'

interface SettingsModalProps {
  onClose: () => void
}

const SettingsModal = ({ onClose }: SettingsModalProps) => {
  const { token, logout } = useAuth()
  const { user, loading, message, updateUser, linkTelegram, setMessage } = useSettings(token)

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')

  useEffect(() => {
    if (user?.email) setEmail(user.email)
  }, [user])

  const isValidEmail = (email: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)

  const canSave =
    (!email || isValidEmail(email)) &&
    (!password || password === confirmPassword) &&
    (email !== user?.email || password.length > 0)

  const handleSave = async () => {
    setMessage(null)

    if (password && password !== confirmPassword) {
      setMessage('Пароли не совпадают')
      return
    }

    if (email && !isValidEmail(email)) {
      setMessage('Некорректный email')
      return
    }

    await updateUser({
      email: email !== user?.email ? email : undefined,
      password: password.length > 0 ? password : undefined
    })

    setPassword('')
    setConfirmPassword('')
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
      <div className="bg-gray-800/80 backdrop-blur-md rounded-2xl p-6 w-full max-w-md shadow-2xl relative animate-fadeIn">
        {/* Кнопка закрытия */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-gray-300 hover:text-white transition text-xl"
        >
          ✕
        </button>

        <h2 className="text-xl font-bold text-white mb-4">Настройки аккаунта</h2>

        {message && <p className="mb-4 text-sm text-red-500">{message}</p>}

        {/* Email */}
        <label className="block mb-1 text-gray-300">Email</label>
        <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={e => setEmail(e.target.value)}
          className="w-full p-3 rounded-xl bg-gray-700 text-white mb-4 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />

        {/* Новый пароль */}
        <label className="block mb-1 text-gray-300">Новый пароль</label>
        <input
          type="password"
          placeholder="Пароль"
          value={password}
          onChange={e => setPassword(e.target.value)}
          className="w-full p-3 rounded-xl bg-gray-700 text-white mb-4 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />

        {/* Подтверждение пароля */}
        <label className="block mb-1 text-gray-300">Повторите пароль</label>
        <input
          type="password"
          placeholder="Подтверждение пароля"
          value={confirmPassword}
          onChange={e => setConfirmPassword(e.target.value)}
          className="w-full p-3 rounded-xl bg-gray-700 text-white mb-4 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />

        {/* Кнопки */}
        <div className="flex justify-between items-center mb-4 gap-3">
          <button
            onClick={handleSave}
            disabled={!canSave || loading}
            className={`flex-1 py-3 rounded-xl font-semibold text-white shadow-lg transition ${
              canSave ? 'bg-indigo-600 hover:bg-indigo-500' : 'bg-gray-600 cursor-not-allowed'
            }`}
          >
            Сохранить
          </button>

          <button
            onClick={linkTelegram}
            disabled={loading}
            className="flex-1 py-3 bg-green-600 hover:bg-green-500 rounded-xl font-semibold text-white shadow-lg transition"
          >
            Привязать Telegram
          </button>
        </div>

        <button
          onClick={logout}
          className="w-full py-3 bg-red-600 hover:bg-red-500 rounded-xl font-semibold text-white shadow-lg transition"
        >
          Выйти
        </button>
      </div>
    </div>
  )
}

export default SettingsModal
