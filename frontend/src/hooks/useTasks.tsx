import { useState, useEffect } from 'react'
import axios from 'axios'
import type { Task } from '@/types'

interface TaskCreate {
  title: string
  description?: string
  category?: string
  deadline?: string
  status?: 'todo' | 'in_progress' | 'done'
}

// Очистка текста от XSS и обрезка длины
const sanitizeInput = (str?: string) => {
  if (!str) return ''
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;')
    .trim()
    .slice(0, 1000)
}

export const useTasks = () => {
  const [tasks, setTasks] = useState<Task[]>([])
  const [categories, setCategories] = useState<string[]>([])
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)

  const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

  const getToken = () => {
    const token = localStorage.getItem('token')
    if (!token || typeof token !== 'string' || token.length < 10) {
      console.warn('Invalid or missing token!')
      return ''
    }
    return token
  }

  const axiosInstance = axios.create({
    baseURL: `${BASE_URL}/tasks/`,
    headers: {
      Authorization: `Bearer ${getToken()}`,
      'Content-Type': 'application/json',
    },
  })

  axiosInstance.interceptors.response.use(
    response => response,
    error => {
      if (error.response?.status === 401) {
        console.error('Unauthorized! Token missing or expired.')
      }
      return Promise.reject(error)
    }
  )

  // ================= GET =================
  const fetchTasks = async () => {
    try {
      const { data } = await axiosInstance.get<Task[]>('')
      setTasks(data)
      const uniqueCategories = Array.from(
        new Set(data.map(t => t.category).filter((c): c is string => !!c))
      )
      setCategories(uniqueCategories)
    } catch (err) {
      console.error('Failed to fetch tasks:', err)
    }
  }

  // ================= CREATE =================
  const createTask = async (task: TaskCreate) => {
    try {
      const safeTask = {
        ...task,
        title: sanitizeInput(task.title),
        description: sanitizeInput(task.description),
        category: sanitizeInput(task.category),
      }
      const { data: newTask } = await axiosInstance.post<Task>('', safeTask)
      setTasks(prev => [...prev, newTask])

      if (newTask.category) {
        setCategories(prev =>
          prev.includes(newTask.category!) ? prev : [...prev, newTask.category!]
        )
      }
    } catch (err) {
      console.error('Failed to create task:', err)
    }
  }

  // ================= UPDATE =================
  const updateTask = async (id: number, updates: Partial<Task>) => {
    try {
      const safeUpdates: Partial<Task> = {
        ...updates,
        title: sanitizeInput(updates.title),
        description: sanitizeInput(updates.description),
        category: sanitizeInput(updates.category),
      }

      const { data: updatedTask } = await axiosInstance.patch<Task>(`${id}`, safeUpdates)

      setTasks(prev => prev.map(t => (t.id === id ? updatedTask : t)))

      if (updatedTask.category) {
        setCategories(prev =>
          prev.includes(updatedTask.category!) ? prev : [...prev, updatedTask.category!]
        )
      }
    } catch (err) {
      console.error('Failed to update task:', err)
    }
  }

  // ================= DELETE =================
  const deleteTask = async (id: number) => {
    try {
      await axiosInstance.delete(`${id}`)
      setTasks(prev => prev.filter(t => t.id !== id))
    } catch (err) {
      console.error('Failed to delete task:', err)
    }
  }

  useEffect(() => {
    fetchTasks()
  }, [])

  return {
    tasks,
    categories,
    selectedCategory,
    setSelectedCategory,
    createTask,
    updateTask,
    deleteTask,
    fetchTasks,
  }
}
