// ---------- Задачи ----------
export interface Task {
  id: number
  user_id: number
  title: string
  description?: string
  status: 'todo' | 'in_progress' | 'done'
  category?: string
  deadline?: string
  created_at: string
  updated_at: string
}

// Для создания или обновления задачи
export interface TaskCreate {
  title: string
  description?: string
  status?: 'todo' | 'in_progress' | 'done'
  category?: string
  deadline?: string
}

// ---------- Пользователь ----------
export interface User {
  id: number
  email?: string
  username?: string
  telegram_id?: number
  created_at: string
}

// ---------- Авторизация ----------
export interface AuthResponse {
  access_token: string
  user_id: number
  email?: string
  username?: string
}
