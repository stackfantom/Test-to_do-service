import axios from 'axios'

const API = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

export interface Task {
  id: number
  title: string
  category: string
  urgent: boolean
  created_at: string
}

export interface Category {
  id: number
  name: string
}

// -----------------------------
// Получить все задачи пользователя
export const getTasks = async (): Promise<Task[]> => {
  const res = await axios.get(`${API}/tasks`)
  return res.data
}

// -----------------------------
// Создать новую задачу
export const createTask = async (title: string, category: string, urgent: boolean = false): Promise<Task> => {
  const res = await axios.post(`${API}/tasks`, { title, category, urgent })
  return res.data
}

// -----------------------------
// Получить категории пользователя
export const getCategories = async (): Promise<Category[]> => {
  const res = await axios.get(`${API}/categories`)
  return res.data
}
