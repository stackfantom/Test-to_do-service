import { useState } from 'react'
import type { Task } from '@/types'
import TaskDetailsModal from './TaskDetailsModal'
import TaskEditModal from './TaskEditModal'

interface TaskCardProps {
  task: Task
  onUpdate: (id: number, updates: Partial<Task>) => void
  onDelete: (id: number) => void
}

const TaskCard = ({ task, onUpdate, onDelete }: TaskCardProps) => {
  const [showDetails, setShowDetails] = useState(false)
  const [editMode, setEditMode] = useState(false)

  return (
    <>
      {/* Карточка задачи */}
      <div
        onClick={() => setShowDetails(true)}
        className="bg-gray-700/80 backdrop-blur-md p-5 rounded-2xl shadow-xl 
                   hover:shadow-indigo-500/50 transition transform hover:-translate-y-1 
                   cursor-pointer"
      >
        <h4 className="text-white font-semibold text-md">{task.title}</h4>
        {task.category && (
          <p className="text-gray-300 text-sm mt-1">{task.category}</p>
        )}
      </div>

      {/* Модалка с деталями */}
      {showDetails && !editMode && (
        <TaskDetailsModal
          task={task}
          onClose={() => setShowDetails(false)}
          onEdit={() => {
            setShowDetails(false)
            setEditMode(true)
          }}
          onDelete={() => {
            if (confirm('Удалить задачу?')) {
              onDelete(task.id)
              setShowDetails(false)
            }
          }}
        />
      )}

      {/* Модалка редактирования */}
      {editMode && (
        <TaskEditModal
          task={task}
          onClose={() => setEditMode(false)}
          onSave={onUpdate}
        />
      )}
    </>
  )
}

export default TaskCard
