import { useState } from 'react'
import type { Task } from '@/types'


interface QuickTaskModalProps {
  onClose: () => void
  onAdd: (task: Task) => void
}

const QuickTaskModal = ({ onClose, onAdd }: QuickTaskModalProps) => {
  const [title, setTitle] = useState('')
  const [dateOption, setDateOption] = useState<'today' | 'tomorrow' | 'custom'>('today')
  const [customDate, setCustomDate] = useState('')

  const formatDate = (date: Date) => {
    const dd = String(date.getDate()).padStart(2, '0')
    const mm = String(date.getMonth() + 1).padStart(2, '0')
    const yyyy = date.getFullYear()
    return `${yyyy}-${mm}-${dd}`
  }

  const handleSubmit = () => {
    const finalTitle = title.trim() || '-'
    const now = new Date()
    let deadline: string | undefined

    if (dateOption === 'today') deadline = formatDate(now)
    else if (dateOption === 'tomorrow') {
        const tomorrow = new Date(now)
        tomorrow.setDate(now.getDate() + 1)
        deadline = formatDate(tomorrow)
    } else if (customDate) {
        deadline = customDate
    } else {
        deadline = formatDate(now)
    }

    onAdd({
        id: Date.now(),      
        user_id: 0,           
        title: finalTitle,
        status: 'todo',        
        category: 'quick',     
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        deadline,
    })

    // сброс состояния
    setTitle('')
    setCustomDate('')
    setDateOption('today')
    onClose()
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
      <div className="bg-gray-800/80 backdrop-blur-md rounded-2xl p-6 w-full max-w-md shadow-2xl relative animate-fadeIn">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-gray-300 hover:text-white transition"
        >
          ✕
        </button>

        <h2 className="text-xl font-bold text-white mb-4">Быстрая задача</h2>

        <input
          type="text"
          placeholder="Название задачи"
          value={title}
          onChange={e => setTitle(e.target.value)}
          className="w-full p-3 rounded-xl bg-gray-700 text-white mb-4 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />

        <div className="flex gap-3 mb-4">
          {['today', 'tomorrow', 'custom'].map(option => (
            <button
              key={option}
              className={`flex-1 py-2 rounded-xl font-medium transition ${
                dateOption === option
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
              onClick={() => setDateOption(option as 'today' | 'tomorrow' | 'custom')}
            >
              {option === 'today' ? 'Сегодня' : option === 'tomorrow' ? 'Завтра' : 'Другая'}
            </button>
          ))}
        </div>

        {dateOption === 'custom' && (
          <input
            type="date"
            value={customDate}
            onChange={e => setCustomDate(e.target.value)}
            className="w-full p-3 rounded-xl bg-gray-700 text-white mb-4 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        )}

        <button
          onClick={handleSubmit}
          className="w-full py-3 bg-indigo-600 hover:bg-indigo-500 rounded-xl font-semibold text-white shadow-lg transition"
        >
          Создать
        </button>
      </div>
    </div>
  )
}

export default QuickTaskModal
