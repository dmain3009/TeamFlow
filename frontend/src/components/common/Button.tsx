import type { ButtonHTMLAttributes, ReactNode } from 'react'
import './common.css'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'default' | 'primary' | 'danger'
  children: ReactNode
}

export default function Button({ variant = 'default', className = '', children, ...props }: ButtonProps) {
  const variantClass = variant === 'primary' ? 'btn--primary' : variant === 'danger' ? 'btn--danger' : ''
  return (
    <button className={`btn ${variantClass} ${className}`.trim()} {...props}>
      {children}
    </button>
  )
}
