/* eslint-disable react-refresh/only-export-components */
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { setUnauthorizedHandler } from '../api/client'
import { authApi } from '../api/endpoints'
import { tokenStore } from '../api/tokenStore'

export const AuthContext = createContext(null)

/** Holds the logged-in user and exposes login / register / logout. */
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(() => Boolean(tokenStore.get()))

  const logout = useCallback(() => {
    tokenStore.clear()
    setUser(null)
  }, [])

  // Restore the session from a saved token on first load.
  useEffect(() => {
    if (!tokenStore.get()) return
    let active = true
    authApi
      .me()
      .then((me) => active && setUser(me))
      .catch(() => active && logout())
      .finally(() => active && setLoading(false))
    return () => {
      active = false
    }
  }, [logout])

  // If any request reports an expired/invalid token, sign the user out.
  useEffect(() => {
    setUnauthorizedHandler(logout)
    return () => setUnauthorizedHandler(null)
  }, [logout])

  const login = useCallback(async (email, password) => {
    const result = await authApi.login({ email, password })
    tokenStore.set(result.access_token)
    setUser(result.user)
    return result.user
  }, [])

  const register = useCallback(
    async ({ name, email, password }) => {
      await authApi.register({ name, email, password })
      return login(email, password)
    },
    [login],
  )

  const value = useMemo(
    () => ({ user, loading, isAdmin: user?.role === 'admin', login, register, logout }),
    [user, loading, login, register, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth must be used inside <AuthProvider>')
  return context
}
