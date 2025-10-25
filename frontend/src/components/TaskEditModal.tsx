import { useState } from 'react'
import type { Task } from '@/types'

interface TaskEditModalProps {
  task: Task
  onClose: () => void
  onSave: (id: number, updates: Partial<Task>) => void
}

const TaskEditModal = ({ task, onClose, onSave }: TaskEditModalProps) => {
  const [title, setTitle] = useState(task.title)
  const [description, setDescription] = useState(task.description || '')
  const [category, setCategory] = useState(task.category || '')
  const [status, setStatus] = useState<Task['status']>(task.status)
  const [deadline, setDeadline] = useState(task.deadline || '')

  const handleSubmit = () => {
    onSave(task.id, { title, description, category, status, deadline })
    onClose()
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
      <div className="bg-gray-800 text-white rounded-2xl p-6 w-full max-w-md shadow-2xl relative animate-fadeIn">
        <button onClick={onClose} className="absolute top-4 right-4 text-gray-300 hover:text-white text-xl">✕</button>

        <h2 className="text-2xl font-bold mb-4">Редактировать задачу</h2>

        <input type="text" value={title} onChange={e => setTitle(e.target.value)}
          className="w-full p-3 rounded-xl bg-gray-700 text-white mb-3 focus:outline-none focus:ring-2 focus:ring-indigo-500" />
        <input type="text" value={description} onChange={e => setDescription(e.target.value)}
          className="w-full p-3 rounded-xl bg-gray-700 text-white mb-3 focus:outline-none focus:ring-2 focus:ring-indigo-500" placeholder="Описание" />
        <input type="text" value={category} onChange={e => setCategory(e.target.value)}
          className="w-full p-3 rounded-xl bg-gray-700 text-white mb-3 focus:outline-none focus:ring-2 focus:ring-indigo-500" placeholder="Категория" />
        <select value={status} onChange={e => setStatus(e.target.value as Task['status'])}
          className="w-full p-3 rounded-xl bg-gray-700 text-white mb-3 focus:outline-none focus:ring-2 focus:ring-indigo-500">
          <option value="todo">📝 В работе</option>
          <option value="in_progress">🚧 В процессе</option>
          <option value="done">✅ Готово</option>
        </select>
        <input type="date" value={deadline} onChange={e => setDeadline(e.target.value)}
          className="w-full p-3 rounded-xl bg-gray-700 text-white mb-4 focus:outline-none focus:ring-2 focus:ring-indigo-500" />

        <button onClick={handleSubmit}
          className="w-full py-3 bg-indigo-600 hover:bg-indigo-500 rounded-xl font-semibold text-white shadow-lg transition">
          Сохранить
        </button>
      </div>
    </div>
  )
}

export default TaskEditModal
