import React, { createContext, useContext, useEffect, useState } from 'react'
import api from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(() => localStorage.getItem('api_sentinel_token'))
  const [loading, setLoading] = useState(true)
  const [authReady, setAuthReady] = useState(false)

  const persistToken = (value) => {
    setToken(value)
    if (value) {
      localStorage.setItem('api_sentinel_token', value)
    } else {
      localStorage.removeItem('api_sentinel_token')
    }
  }

  const logout = () => {
    persistToken(null)
    setUser(null)
  }

  const syncCurrentUser = async () => {
    if (!token) {
      setLoading(false)
      setAuthReady(true)
      return
    }

    try {
      const response = await api.get('/auth/me')
      setUser(response.data)
    } catch (error) {
      logout()
    } finally {
      setLoading(false)
      setAuthReady(true)
    }
  }

  useEffect(() => {
    syncCurrentUser()
  }, [token])

  useEffect(() => {
    const handleInvalidAuth = () => {
      logout()
    }

    window.addEventListener('api-sentinel-auth-invalid', handleInvalidAuth)
    return () => window.removeEventListener('api-sentinel-auth-invalid', handleInvalidAuth)
  }, [])

  const login = async (payload) => {
    const response = await api.post('/auth/login', payload)
    persistToken(response.data.access_token)
    const me = await api.get('/auth/me')
    setUser(me.data)
    return response.data
  }

  const register = async (payload) => {
    await api.post('/auth/register', payload)
    return login({ email: payload.email, password: payload.password })
  }

  return (
    <AuthContext.Provider value={{ user, token, loading, authReady, login, register, logout, setUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}
