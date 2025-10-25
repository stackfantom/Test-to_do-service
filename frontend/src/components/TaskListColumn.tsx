import TaskCard from './TaskCard'
import type { Task } from '@/types'

interface TaskListColumnProps {
  title: string
  tasks: Task[]
  onUpdate: (id: number, updates: Partial<Task>) => void
  onDelete: (id: number) => void
}

const TaskListColumn = ({ title, tasks, onUpdate, onDelete }: TaskListColumnProps) => {
  return (
    <div className="flex-1 min-w-[250px] bg-gray-800/80 backdrop-blur-md 
                    p-4 rounded-2xl shadow-2xl flex flex-col">
      <h3 className="text-white font-bold text-lg mb-4">{title}</h3>

      <div className="flex-1 flex flex-col space-y-4">
        {tasks.map(task => (
          <TaskCard
            key={task.id}
            task={task}
            onUpdate={onUpdate}
            onDelete={onDelete}
          />
        ))}
        <div className="flex-1" />
      </div>
    </div>
  )
}

export default TaskListColumn
