import { act, render, screen, waitFor } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { authApi } from '../api/endpoints'
import { tokenStore } from '../api/tokenStore'
import { AuthProvider, useAuth } from './AuthContext'

vi.mock('../api/endpoints', () => ({ authApi: { login: vi.fn(), register: vi.fn(), me: vi.fn() } }))

let auth
function Probe() {
  auth = useAuth()
  return <div>{auth.loading ? 'loading' : auth.user ? `hello ${auth.user.name}` : 'anonymous'}</div>
}

describe('AuthProvider', () => {
  it('logs in, stores the token and exposes the user', async () => {
    authApi.login.mockResolvedValue({ access_token: 't0k', user: { name: 'Alice', role: 'user' } })
    render(<AuthProvider><Probe /></AuthProvider>)

    await act(() => auth.login('alice@example.com', 'password123'))

    expect(tokenStore.get()).toBe('t0k')
    expect(screen.getByText('hello Alice')).toBeInTheDocument()
    expect(auth.isAdmin).toBe(false)
  })

  it('registers and then logs the new user in', async () => {
    authApi.register.mockResolvedValue({ id: 'u1' })
    authApi.login.mockResolvedValue({ access_token: 't0k', user: { name: 'Alice', role: 'user' } })
    render(<AuthProvider><Probe /></AuthProvider>)

    await act(() => auth.register({ name: 'Alice', email: 'alice@example.com', password: 'password123' }))

    expect(authApi.login).toHaveBeenCalledWith({ email: 'alice@example.com', password: 'password123' })
    expect(screen.getByText('hello Alice')).toBeInTheDocument()
  })

  it('restores the session from a stored token', async () => {
    tokenStore.set('saved')
    authApi.me.mockResolvedValue({ name: 'Admin', role: 'admin' })

    render(<AuthProvider><Probe /></AuthProvider>)

    expect(await screen.findByText('hello Admin')).toBeInTheDocument()
    expect(auth.isAdmin).toBe(true)
  })

  it('drops an invalid stored token', async () => {
    tokenStore.set('expired')
    authApi.me.mockRejectedValue(new Error('Token has expired'))

    render(<AuthProvider><Probe /></AuthProvider>)

    await waitFor(() => expect(screen.getByText('anonymous')).toBeInTheDocument())
    expect(tokenStore.get()).toBeNull()
  })

  it('logs out', async () => {
    authApi.login.mockResolvedValue({ access_token: 't0k', user: { name: 'Alice', role: 'user' } })
    render(<AuthProvider><Probe /></AuthProvider>)
    await act(() => auth.login('alice@example.com', 'password123'))

    act(() => auth.logout())

    expect(screen.getByText('anonymous')).toBeInTheDocument()
    expect(tokenStore.get()).toBeNull()
  })
})
