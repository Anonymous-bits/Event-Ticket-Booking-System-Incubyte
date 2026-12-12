import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { bookingsApi, eventsApi } from './api/endpoints'
import { AuthContext } from './context/AuthContext'
import { ToastProvider } from './context/ToastContext'
import { admin, alice } from './test/utils'

vi.mock('./api/endpoints', () => ({
  eventsApi: { listUpcoming: vi.fn(), search: vi.fn() },
  bookingsApi: { mine: vi.fn() },
}))

function renderApp(route, user, extra = {}) {
  const value = { user, isAdmin: user?.role === 'admin', loading: false, login: vi.fn(), register: vi.fn(), logout: vi.fn(), ...extra }
  return render(
    <MemoryRouter initialEntries={[route]}>
      <ToastProvider>
        <AuthContext.Provider value={value}>
          <App />
        </AuthContext.Provider>
      </ToastProvider>
    </MemoryRouter>,
  )
}

describe('App routing', () => {
  beforeEach(() => {
    eventsApi.listUpcoming.mockResolvedValue([])
    eventsApi.search.mockResolvedValue([])
    bookingsApi.mine.mockResolvedValue([])
  })

  it('sends anonymous visitors to the login page', () => {
    renderApp('/bookings', null)

    expect(screen.getByRole('heading', { name: 'Welcome back' })).toBeInTheDocument()
  })

  it('sends logged-in users away from the login page', async () => {
    renderApp('/login', alice)

    expect(await screen.findByText('Find your next experience')).toBeInTheDocument()
  })

  it('hides the admin page and link from regular users', async () => {
    renderApp('/admin', alice)

    expect(await screen.findByText('Find your next experience')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Admin' })).toBeNull()
  })

  it('shows the admin page to admins', async () => {
    renderApp('/admin', admin)

    expect(await screen.findByRole('heading', { name: 'Manage events' })).toBeInTheDocument()
  })

  it('navigates between pages from the navbar and logs out', async () => {
    const logout = vi.fn()
    renderApp('/', alice, { logout })

    await userEvent.click(screen.getAllByRole('link', { name: 'My bookings' })[0])
    expect(await screen.findByRole('heading', { name: 'My bookings' })).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'Log out' }))
    expect(logout).toHaveBeenCalled()
  })

  it('shows a not found page for unknown routes', async () => {
    renderApp('/nope', alice)

    expect(await screen.findByText('Page not found')).toBeInTheDocument()
  })
})
