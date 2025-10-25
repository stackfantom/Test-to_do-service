import type { ReactNode } from 'react'

interface AuthLayoutProps {
  children: ReactNode
  className?: string
}

const AuthLayout = ({ children, className = '' }: AuthLayoutProps) => {
  return (
    <div
      className="min-h-screen flex items-center justify-center bg-cover bg-center bg-fixed"
      style={{ backgroundImage: "url('/img/auth/background.webp')" }}
    >
      <div
        className={`w-full max-w-md p-8 rounded-3xl shadow-2xl 
          bg-backgroundLight dark:bg-backgroundDark backdrop-blur-md 
          transition-colors ${className}`}
      >
        {children}
      </div>
    </div>
  )
}

export default AuthLayout
