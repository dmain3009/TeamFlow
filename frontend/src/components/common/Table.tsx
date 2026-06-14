import type { ReactNode } from 'react'
import './common.css'

interface TableProps {
  columns: { key: string; label: string }[]
  children: ReactNode
}

export default function Table({ columns, children }: TableProps) {
  return (
    <table className="common-table">
      <thead>
        <tr>
          {columns.map((col) => (
            <th key={col.key}>{col.label}</th>
          ))}
        </tr>
      </thead>
      <tbody>{children}</tbody>
    </table>
  )
}
