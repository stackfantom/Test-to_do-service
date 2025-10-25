import { useState } from 'react'
import DatePicker from 'react-datepicker'

interface AddTaskModalProps {
  onClose: () => void
  onAdd: (task: {
    title: string
    description?: string
    category?: string
    deadline?: string
    status: 'todo' | 'in_progress' | 'done'
  }) => void
}

const AddTaskModal = ({ onClose, onAdd }: AddTaskModalProps) => {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [status, setStatus] = useState<'todo' | 'in_progress' | 'done'>('todo')
  const [category, setCategory] = useState('')
  const [deadline, setDeadline] = useState<Date | null>(null)

  const handleSubmit = () => {
    if (!title.trim()) {
      alert('Введите заголовок')
      return
    }
    onAdd({
      title,
      description: description || undefined,
      category: category || undefined,
      status,
      deadline: deadline ? deadline.toISOString() : undefined,
    })
    onClose()
  }

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50">
      <div className="bg-gray-800 text-white w-full max-w-md p-6 rounded-2xl shadow-2xl relative animate-fadeIn">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-gray-400 hover:text-gray-200 text-xl"
        >
          ✕
        </button>

        <h2 className="text-2xl font-bold mb-5 text-center">🆕 Новая задача</h2>

        <div className="flex flex-col gap-4">
          <input
            type="text"
            placeholder="Введите заголовок задачи"
            className="bg-gray-700 text-gray-100 p-3 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none"
            value={title}
            onChange={e => setTitle(e.target.value)}
          />

          <textarea
            placeholder="Введите описание задачи"
            className="bg-gray-700 text-gray-100 p-3 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none resize-none h-24"
            value={description}
            onChange={e => setDescription(e.target.value)}
          />

          <select
            className="bg-gray-700 text-gray-100 p-3 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none"
            value={status}
            onChange={e => setStatus(e.target.value as 'todo' | 'in_progress' | 'done')}
          >
            <option value="todo">📝 В планах</option>
            <option value="in_progress">🚧 В процессе</option>
            <option value="done">✅ Выполнено</option>
          </select>

          <input
            type="text"
            placeholder="Введите категорию (опционально)"
            className="bg-gray-700 text-gray-100 p-3 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none"
            value={category}
            onChange={e => setCategory(e.target.value)}
          />

          <div>
            <p className="mb-2 text-sm text-gray-300">📅 Выберите дедлайн:</p>
            <DatePicker
              selected={deadline}
              onChange={date => setDeadline(date)}
              dateFormat="dd-MM-yyyy"
              className="bg-gray-700 text-gray-100 p-3 rounded-lg w-full focus:ring-2 focus:ring-indigo-500 outline-none cursor-pointer"
              placeholderText="Выберите дату"
              showPopperArrow={false}
            />
          </div>
        </div>

        <button
          onClick={handleSubmit}
          className="mt-6 bg-indigo-600 hover:bg-indigo-500 w-full p-3 rounded-lg text-lg font-semibold transition"
        >
          Создать задачу
        </button>
      </div>
    </div>
  )
}

export default AddTaskModal
