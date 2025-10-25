import type { Task } from '@/types'

interface TaskDetailsModalProps {
  task: Task
  onClose: () => void
  onEdit?: () => void
  onDelete: () => void
}

const TaskDetailsModal = ({ task, onClose, onEdit, onDelete }: TaskDetailsModalProps) => {
  const formatDate = (dateStr?: string) => dateStr ? dateStr.split('T')[0] : '-'

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
      <div className="bg-gray-800 text-white rounded-2xl p-6 w-full max-w-md shadow-2xl relative animate-fadeIn">
        <button onClick={onClose} className="absolute top-4 right-4 text-gray-300 hover:text-white text-xl">✕</button>

        <h2 className="text-2xl font-bold mb-4">{task.title}</h2>
        {task.description && <p className="text-gray-300 mb-3"><span className="font-semibold">Описание:</span> {task.description}</p>}
        {task.category && <p className="text-gray-300 mb-3"><span className="font-semibold">Категория:</span> {task.category}</p>}
        <p className="text-gray-300 mb-3">
          <span className="font-semibold">Статус:</span> {task.status === 'todo' ? '📝 В работе' : task.status === 'in_progress' ? '🚧 В процессе' : '✅ Готово'}
        </p>
        {task.deadline && <p className="text-gray-300 mb-3"><span className="font-semibold">Дедлайн:</span> {formatDate(task.deadline)}</p>}

        <div className="flex gap-4 mt-4">
          {onEdit && (
            <button onClick={onEdit} className="bg-indigo-600 hover:bg-indigo-500 text-white py-2 px-4 rounded-lg transition">
              Редактировать
            </button>
          )}
          <button onClick={onDelete} className="bg-red-600 hover:bg-red-500 text-white py-2 px-4 rounded-lg transition">
            Удалить
          </button>
        </div>
      </div>
    </div>
  )
}

export default TaskDetailsModal
