import { render } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { AuthContext } from '../context/AuthContext'
import { ToastProvider } from '../context/ToastContext'

export const alice = { id: 'u1', name: 'Alice', email: 'alice@example.com', role: 'user' }
export const admin = { id: 'a1', name: 'Admin', email: 'admin@example.com', role: 'admin' }

export function makeEvent(overrides = {}) {
  return {
    id: 'e1',
    code: 'ROCK-1',
    name: 'Rock Night',
    venue: 'Madison Hall',
    category: 'concert',
    date_time: '2030-07-15T19:30:00Z',
    ticket_price: 49.99,
    seats_available: 100,
    has_started: false,
    sold_out: false,
    ...overrides,
  }
}

export function makeBooking(overrides = {}) {
  return {
    id: 'b1',
    user_id: 'u1',
    event_id: 'e1',
    event_code: 'ROCK-1',
    event_name: 'Rock Night',
    venue: 'Madison Hall',
    event_date_time: '2030-07-15T19:30:00Z',
    tickets: 2,
    unit_price: 49.99,
    total_price: 99.98,
    status: 'confirmed',
    booked_at: '2030-06-01T12:00:00Z',
    cancelled_at: null,
    can_cancel: true,
    ...overrides,
  }
}

/** Render a component with router, toasts and a fake auth context. */
export function renderWithProviders(ui, { user = alice, auth = {}, route = '/', path = '*' } = {}) {
  const authValue = {
    user,
    isAdmin: user?.role === 'admin',
    loading: false,
    login: async () => user,
    register: async () => user,
    logout: () => {},
    ...auth,
  }
  return render(
    <MemoryRouter initialEntries={[route]}>
      <ToastProvider>
        <AuthContext.Provider value={authValue}>
          <Routes>
            <Route path={path} element={ui} />
            <Route path="/" element={path === '/' ? ui : <div>Home page</div>} />
            <Route path="/login" element={path === '/login' ? ui : <div>Login page</div>} />
          </Routes>
        </AuthContext.Provider>
      </ToastProvider>
    </MemoryRouter>,
  )
}
