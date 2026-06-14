import { createContext, type ReactNode } from 'react'

// TODO: JWT auth state (этап 2 backlog)

export const AuthContext = createContext<null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  return <AuthContext.Provider value={null}>{children}</AuthContext.Provider>
}
