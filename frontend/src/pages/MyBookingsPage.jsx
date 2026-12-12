import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { bookingsApi } from '../api/endpoints'
import ConfirmDialog from '../components/ConfirmDialog'
import { EmptyState, ErrorMessage, Spinner } from '../components/ui'
import { useToast } from '../context/ToastContext'
import { formatDateTime, formatPrice } from '../utils/format'

function StatusBadge({ status }) {
  const style = status === 'confirmed' ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-200 text-slate-600'
  return <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${style}`}>{status}</span>
}

/** The logged-in user's bookings, with Cancel on bookings that can still be cancelled. */
export default function MyBookingsPage() {
  const { notify } = useToast()
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [toCancel, setToCancel] = useState(null)

  useEffect(() => {
    bookingsApi
      .mine()
      .then(setBookings)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  async function cancelBooking() {
    const updated = await bookingsApi.cancel(toCancel.id)
    setBookings((all) => all.map((b) => (b.id === updated.id ? { ...b, ...updated, id: toCancel.id } : b)))
    setToCancel(null)
    notify('Booking cancelled. Your tickets were released.', 'success')
  }

  if (loading) return <Spinner label="Loading bookings" />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">My bookings</h1>
        <p className="text-sm text-slate-500">You can cancel a booking any time before the event starts.</p>
      </div>

      <ErrorMessage>{error}</ErrorMessage>

      {bookings.length === 0 && !error ? (
        <EmptyState
          title="No bookings yet"
          message="When you book tickets they will show up here."
          action={
            <Link to="/" className="btn-primary">
              Browse events
            </Link>
          }
        />
      ) : (
        <ul className="space-y-4">
          {bookings.map((booking) => (
            <li key={booking.id} data-testid={`booking-${booking.id}`} className={`card flex flex-col gap-4 p-5 sm:flex-row sm:items-center ${booking.status === 'cancelled' ? 'opacity-70' : ''}`}>
              <div className="flex-1 space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <h2 className="font-semibold text-slate-900">{booking.event_name}</h2>
                  <StatusBadge status={booking.status} />
                </div>
                <p className="text-sm text-slate-600">
                  {booking.venue} · {formatDateTime(booking.event_date_time)}
                </p>
                <p className="text-xs text-slate-400">
                  {booking.event_code} · Booked {formatDateTime(booking.booked_at)}
                </p>
              </div>
              <div className="flex items-center justify-between gap-6 sm:justify-end">
                <div className="text-right">
                  <p className="text-xs text-slate-500">
                    {booking.tickets} × {formatPrice(booking.unit_price)}
                  </p>
                  <p className="text-lg font-bold text-slate-900">{formatPrice(booking.total_price)}</p>
                </div>
                {booking.can_cancel && (
                  <button className="btn px-3 text-rose-600 ring-1 ring-rose-200 hover:bg-rose-50" onClick={() => setToCancel(booking)}>
                    Cancel
                  </button>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}

      {toCancel && (
        <ConfirmDialog
          title="Cancel this booking?"
          message={`Your ${toCancel.tickets} ticket(s) for "${toCancel.event_name}" will be released. This cannot be undone.`}
          confirmLabel="Yes, cancel booking"
          cancelLabel="Keep booking"
          onConfirm={cancelBooking}
          onClose={() => setToCancel(null)}
        />
      )}
    </div>
  )
}
