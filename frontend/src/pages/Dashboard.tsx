import { useState, useMemo } from 'react'
import { useTasks } from '@/hooks/useTasks'
import TaskListColumn from '../components/TaskListColumn'
import DashboardHeader from '@/components/DashboardHeader'
import AddTaskModal from '@/components/AddTaskModal'
import QuickTaskModal from '@/components/QuickTaskModal'
import type { Task } from '@/types'

type StatusKey = 'todo' | 'in_progress' | 'done'
type DeadlineKey = 'today' | 'week' | 'overdue'

const Dashboard = () => {
  const { tasks, createTask, updateTask, deleteTask, categories } = useTasks()

  const [showAddModal, setShowAddModal] = useState(false)
  const [showQuickModal, setShowQuickModal] = useState(false)

  const [activeFilters, setActiveFilters] = useState({
    category: null as string | null,
    status: [] as StatusKey[],
    deadline: [] as DeadlineKey[],
  })

  const statuses: { key: StatusKey; label: string }[] = [
    { key: 'todo', label: '📝 В работе' },
    { key: 'in_progress', label: '🚧 В процессе' },
    { key: 'done', label: '✅ Готово' },
  ]

  // Фильтрация задач
  const filteredTasks = useMemo(() => {
    const now = new Date()
    const weekEnd = new Date()
    weekEnd.setDate(now.getDate() + 7)

    return tasks.filter(task => {
      // Категория
      if (activeFilters.category && task.category !== activeFilters.category) return false

      // Статус
      if (activeFilters.status.length && !activeFilters.status.includes(task.status)) return false

      // Дедлайн
      if (activeFilters.deadline.length && task.deadline) {
        const taskDate = new Date(task.deadline)
        const deadlineMatches = activeFilters.deadline.some(d => {
          if (d === 'today') return taskDate.toDateString() === now.toDateString()
          if (d === 'week') return taskDate >= now && taskDate <= weekEnd
          if (d === 'overdue') return taskDate < now
          return false
        })
        if (!deadlineMatches) return false
      } else if (activeFilters.deadline.length && !task.deadline) return false

      return true
    })
  }, [tasks, activeFilters])

  // Группировка по статусу
  const tasksByStatus: Record<StatusKey, Task[]> = {
    todo: filteredTasks.filter(t => t.status === 'todo'),
    in_progress: filteredTasks.filter(t => t.status === 'in_progress'),
    done: filteredTasks.filter(t => t.status === 'done'),
  }

  return (
    <div className="min-h-screen w-full flex bg-gray-900 text-gray-100">
      {/* Sidebar */}
      <aside className="w-64 bg-gray-800/95 backdrop-blur-lg shadow-2xl border-r border-gray-700 p-6 flex flex-col min-h-screen overflow-y-auto">
        <h2 className="text-xl font-bold mb-4">Фильтры</h2>

        <button
          className="mb-4 text-sm px-2 py-1 bg-red-600 hover:bg-red-500 rounded"
          onClick={() =>
            setActiveFilters({ category: null, status: [], deadline: [] })
          }
        >
          Сбросить все
        </button>

        {/* Категории */}
        <h3 className="font-semibold mt-4 mb-2">Категория</h3>
        <ul className="space-y-1">
          <li
            onClick={() => setActiveFilters(f => ({ ...f, category: null }))}
            className={`cursor-pointer px-2 py-1 rounded ${
              !activeFilters.category ? 'bg-indigo-600' : 'hover:bg-gray-700'
            }`}
          >
            Все
          </li>
          {categories.map(c => (
            <li
              key={c}
              onClick={() => setActiveFilters(f => ({ ...f, category: c }))}
              className={`cursor-pointer px-2 py-1 rounded ${
                activeFilters.category === c ? 'bg-indigo-600' : 'hover:bg-gray-700'
              }`}
            >
              {c}
            </li>
          ))}
        </ul>

        {/* Статус */}
        <h3 className="font-semibold mt-4 mb-2">Статус</h3>
        <ul className="space-y-1">
          {statuses.map(s => (
            <li
              key={s.key}
              onClick={() =>
                setActiveFilters(f => ({
                  ...f,
                  status: f.status.includes(s.key)
                    ? f.status.filter(st => st !== s.key)
                    : [...f.status, s.key],
                }))
              }
              className={`cursor-pointer px-2 py-1 rounded ${
                activeFilters.status.includes(s.key) ? 'bg-indigo-600' : 'hover:bg-gray-700'
              }`}
            >
              {s.label}
            </li>
          ))}
        </ul>

        {/* Дедлайн */}
        <h3 className="font-semibold mt-4 mb-2">Срок</h3>
        <ul className="space-y-1">
          {['today', 'week', 'overdue'].map(d => (
            <li
              key={d}
              onClick={() =>
                setActiveFilters(f => ({
                  ...f,
                  deadline: f.deadline.includes(d as DeadlineKey)
                    ? f.deadline.filter(dl => dl !== d)
                    : [...f.deadline, d as DeadlineKey],
                }))
              }
              className={`cursor-pointer px-2 py-1 rounded ${
                activeFilters.deadline.includes(d as DeadlineKey)
                  ? 'bg-indigo-600'
                  : 'hover:bg-gray-700'
              }`}
            >
              {d === 'today' ? 'Сегодня' : d === 'week' ? 'На неделе' : 'Просроченные'}
            </li>
          ))}
        </ul>

        {/* Добавление задачи */}
        <button
          onClick={() => setShowAddModal(true)}
          className="mt-6 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl py-2 text-center font-medium shadow-lg transition"
        >
          + Добавить задачу
        </button>
      </aside>

      {/* Основной контент */}
      <main className="flex-1 flex flex-col p-6 md:p-10 overflow-auto">
        <DashboardHeader
          totalTasks={filteredTasks.length}
          onAddTask={task => createTask({ ...task, status: task.status ?? 'todo' })}
        />

        <div className="flex flex-row gap-6 mt-8 min-h-[80vh]">
          {statuses.map(status => (
            <TaskListColumn
              key={status.key}
              title={status.label}
              tasks={tasksByStatus[status.key]}
              onUpdate={updateTask}
              onDelete={deleteTask}
            />
          ))}
        </div>
      </main>

      {/* Модальные окна */}
      {showAddModal && (
        <AddTaskModal
          onClose={() => setShowAddModal(false)}
          onAdd={task => {
            createTask({ ...task, status: task.status ?? 'todo' })
            setShowAddModal(false)
          }}
        />
      )}

      {showQuickModal && (
        <QuickTaskModal
          onClose={() => setShowQuickModal(false)}
          onAdd={task => {
            createTask({ ...task, status: 'todo' })
            setShowQuickModal(false)
          }}
        />
      )}
    </div>
  )
}

export default Dashboard
