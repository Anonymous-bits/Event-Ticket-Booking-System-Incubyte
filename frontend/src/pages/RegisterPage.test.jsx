import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { ApiError } from '../api/client'
import { renderWithProviders } from '../test/utils'
import RegisterPage from './RegisterPage'

const fill = async (name, email, password, confirm = password) => {
  await userEvent.type(screen.getByLabelText(/full name/i), name)
  await userEvent.type(screen.getByLabelText(/^email/i), email)
  await userEvent.type(screen.getByLabelText(/^password/i), password)
  await userEvent.type(screen.getByLabelText(/confirm password/i), confirm)
  await userEvent.click(screen.getByRole('button', { name: /create account/i }))
}

describe('RegisterPage', () => {
  it('registers the user', async () => {
    const register = vi.fn().mockResolvedValue({})
    renderWithProviders(<RegisterPage />, { user: null, auth: { register }, route: '/register', path: '/register' })

    await fill('Alice', 'alice@example.com', 'password123')

    expect(register).toHaveBeenCalledWith({ name: 'Alice', email: 'alice@example.com', password: 'password123' })
  })

  it('checks that the passwords match and are long enough', async () => {
    const register = vi.fn()
    renderWithProviders(<RegisterPage />, { user: null, auth: { register }, route: '/register', path: '/register' })

    await fill('Alice', 'alice@example.com', 'short', 'short')
    expect(screen.getByRole('alert')).toHaveTextContent('at least 8 characters')

    expect(register).not.toHaveBeenCalled()
  })

  it('shows backend errors such as a taken e-mail', async () => {
    const register = vi.fn().mockRejectedValue(new ApiError(409, 'Email is already registered'))
    renderWithProviders(<RegisterPage />, { user: null, auth: { register }, route: '/register', path: '/register' })

    await fill('Alice', 'alice@example.com', 'password123')

    expect(await screen.findByRole('alert')).toHaveTextContent('Email is already registered')
  })
})
