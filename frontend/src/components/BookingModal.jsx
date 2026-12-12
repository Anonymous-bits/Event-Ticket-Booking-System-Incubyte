import { useState } from 'react'
import { eventsApi } from '../api/endpoints'
import { formatDateTime, formatPrice } from '../utils/format'
import { validateTickets } from '../utils/validation'
import Modal from './Modal'
import { ErrorMessage } from './ui'

/** Lets the user choose how many tickets to book and confirms the booking. */
export default function BookingModal({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState('1')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const count = /^\d+$/.test(tickets) ? Number(tickets) : 0
  const maxSelectable = Math.max(1, Math.min(event.seats_available, 10))

  async function handleSubmit(e) {
    e.preventDefault()
    const validationError = validateTickets(tickets, event.seats_available)
    if (validationError) return setError(validationError)
    setError('')
    setSubmitting(true)
    try {
      onBooked(await eventsApi.book(event.id, Number(tickets)))
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Modal title="Book tickets" onClose={onClose}>
      <form onSubmit={handleSubmit} className="space-y-5" noValidate>
        <div className="rounded-xl bg-slate-50 p-4">
          <p className="font-semibold text-slate-900">{event.name}</p>
          <p className="text-sm text-slate-600">
            {event.venue} · {formatDateTime(event.date_time)}
          </p>
          <p className="mt-1 text-sm text-slate-600">
            {formatPrice(event.ticket_price)} per ticket · {event.seats_available} seats left
          </p>
        </div>

        <div>
          <label htmlFor="tickets" className="label">
            Number of tickets
          </label>
          <div className="flex items-center gap-2">
            <button type="button" className="btn-secondary h-10 w-10 p-0" aria-label="One less ticket" onClick={() => setTickets(String(Math.max(1, count - 1)))}>
              −
            </button>
            <input
              id="tickets"
              type="number"
              inputMode="numeric"
              min="1"
              max={event.seats_available}
              step="1"
              className="input w-24 text-center"
              value={tickets}
              onChange={(e) => setTickets(e.target.value)}
            />
            <button type="button" className="btn-secondary h-10 w-10 p-0" aria-label="One more ticket" onClick={() => setTickets(String(Math.min(event.seats_available, count + 1)))}>
              +
            </button>
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            {Array.from({ length: maxSelectable }, (_, i) => i + 1).map((n) => (
              <button
                key={n}
                type="button"
                onClick={() => setTickets(String(n))}
                className={`h-8 w-8 rounded-full text-xs font-semibold ${count === n ? 'bg-brand-600 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}`}
                aria-label={`${n} tickets`}
              >
                {n}
              </button>
            ))}
          </div>
        </div>

        <div className="flex items-center justify-between rounded-xl border border-brand-100 bg-brand-50 px-4 py-3">
          <span className="text-sm font-medium text-slate-700">Total</span>
          <span data-testid="booking-total" className="text-xl font-bold text-brand-700">
            {count > 0 ? formatPrice(count * Number(event.ticket_price)) : '—'}
          </span>
        </div>

        <ErrorMessage>{error}</ErrorMessage>

        <div className="flex justify-end gap-2">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Not now
          </button>
          <button type="submit" className="btn-primary" disabled={submitting}>
            {submitting ? 'Booking…' : 'Confirm booking'}
          </button>
        </div>
      </form>
    </Modal>
  )
}
