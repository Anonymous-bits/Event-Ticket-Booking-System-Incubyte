import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import Navbar from './Navbar'
import { Spinner } from './ui'

/** Pages for logged-in users, rendered inside the main layout. */
export function ProtectedLayout() {
  const { user, loading } = useAuth()
  const location = useLocation()
  if (loading) return <Spinner label="Checking session" />
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        <Outlet />
      </main>
    </div>
  )
}

/** Admin-only pages; other users are sent back to the dashboard. */
export function AdminOnly() {
  const { isAdmin } = useAuth()
  return isAdmin ? <Outlet /> : <Navigate to="/" replace />
}

/** Login/register: already logged-in users go straight to the dashboard. */
export function GuestOnly() {
  const { user, loading } = useAuth()
  if (loading) return <Spinner label="Checking session" />
  return user ? <Navigate to="/" replace /> : <Outlet />
}
