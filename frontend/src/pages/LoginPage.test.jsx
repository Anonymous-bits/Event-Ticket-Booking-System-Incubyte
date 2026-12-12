import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { ApiError } from '../api/client'
import { renderWithProviders } from '../test/utils'
import LoginPage from './LoginPage'

describe('LoginPage', () => {
  it('logs in and navigates to the events page', async () => {
    const login = vi.fn().mockResolvedValue({ name: 'Alice' })
    renderWithProviders(<LoginPage />, { user: null, auth: { login }, route: '/login', path: '/login' })

    await userEvent.type(screen.getByLabelText(/email/i), 'alice@example.com')
    await userEvent.type(screen.getByLabelText(/password/i), 'password123')
    await userEvent.click(screen.getByRole('button', { name: /log in/i }))

    expect(login).toHaveBeenCalledWith('alice@example.com', 'password123')
    expect(await screen.findByText('Home page')).toBeInTheDocument()
  })

  it('shows the error message for bad credentials', async () => {
    const login = vi.fn().mockRejectedValue(new ApiError(401, 'Invalid email or password'))
    renderWithProviders(<LoginPage />, { user: null, auth: { login }, route: '/login', path: '/login' })

    await userEvent.type(screen.getByLabelText(/email/i), 'alice@example.com')
    await userEvent.type(screen.getByLabelText(/password/i), 'wrong-pass')
    await userEvent.click(screen.getByRole('button', { name: /log in/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid email or password')
  })
})
