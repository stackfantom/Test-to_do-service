import type { ReactNode } from 'react'

interface ButtonProps {
  children: ReactNode
  onClick?: () => void
  className?: string
}

const Button = ({ children, onClick, className = '' }: ButtonProps) => {
  return (
    <button
      onClick={onClick}
      className={`px-4 py-2 rounded-xl font-semibold shadow-lg transition-colors duration-300 bg-indigo-600 hover:bg-indigo-500 text-white ${className}`}
    >
      {children}
    </button>
  )
}

export default Button
