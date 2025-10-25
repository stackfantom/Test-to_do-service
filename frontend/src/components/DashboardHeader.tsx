import { useState } from 'react'
import QuickTaskModal from './QuickTaskModal'
import SettingsModal from '@/components/SettingsModal'
import { FiLogOut, FiSettings } from 'react-icons/fi'
import type { Task } from '@/types'

interface DashboardHeaderProps {
  totalTasks: number
  onAddTask: (task: Task) => void
}

const DashboardHeader = ({ totalTasks, onAddTask }: DashboardHeaderProps) => {
  const [showQuickModal, setShowQuickModal] = useState(false)
  const [showSettingsModal, setShowSettingsModal] = useState(false)

  const handleLogout = () => {
    localStorage.removeItem('token')
    window.location.href = '/login'
  }

  return (
    <>
      <div className="bg-gray-800/70 backdrop-blur-md p-4 rounded-2xl shadow-2xl flex justify-between items-center flex-wrap gap-4">
        <h1 className="text-2xl font-bold text-white">
          📋 Задачи ({totalTasks})
        </h1>

        <div className="flex gap-3">
          {/* Быстрое добавление задачи */}
          <button
            onClick={() => setShowQuickModal(true)}
            className="bg-indigo-600 hover:bg-indigo-500 text-white rounded-full w-10 h-10 flex items-center justify-center text-2xl shadow-lg transition"
            title="Быстрое добавление задачи"
          >
            +
          </button>

          {/* Настройки */}
          <button
            onClick={() => setShowSettingsModal(true)}
            className="bg-gray-700 hover:bg-gray-600 text-white rounded-full w-10 h-10 flex items-center justify-center text-xl shadow-lg transition"
            title="Настройки"
          >
            <FiSettings />
          </button>

          {/* Logout */}
          <button
            onClick={handleLogout}
            className="bg-red-600 hover:bg-red-500 text-white rounded-full w-10 h-10 flex items-center justify-center text-xl shadow-lg transition"
            title="Выйти"
          >
            <FiLogOut />
          </button>
        </div>
      </div>

      {/* Модальное окно быстрого добавления */}
      {showQuickModal && (
        <QuickTaskModal
          onClose={() => setShowQuickModal(false)}
          onAdd={(task) => {
            onAddTask(task)
            setShowQuickModal(false)
          }}
        />
      )}

      {/* Модальное окно настроек */}
      {showSettingsModal && (
        <SettingsModal
          onClose={() => setShowSettingsModal(false)}
        />
      )}
    </>
  )
}

export default DashboardHeader
