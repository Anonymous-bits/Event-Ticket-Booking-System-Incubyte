import { formatDateParts, formatDateTime, formatPrice } from '../utils/format'
import { CategoryBadge } from './ui'

/** One event in the grid. Booking is disabled when the event is sold out or has started. */
export default function EventCard({ event, onBook, isAdmin = false, onEdit, onAddSeats, onDelete }) {
  const { day, month } = formatDateParts(event.date_time)
  const unavailableReason = event.has_started ? 'Event started' : event.sold_out ? 'Sold out' : null
  const lowStock = !unavailableReason && event.seats_available <= 10

  return (
    <article className="card group flex flex-col overflow-hidden transition hover:-translate-y-0.5 hover:shadow-lg">
      <div className="relative h-28 bg-gradient-to-br from-brand-600 via-violet-600 to-fuchsia-500 p-4">
        <div className="absolute right-4 top-4 rounded-xl bg-white/95 px-3 py-1.5 text-center shadow">
          <div className="text-[10px] font-bold tracking-widest text-brand-600">{month}</div>
          <div className="text-xl font-extrabold leading-none text-slate-900">{day}</div>
        </div>
        <span className="rounded-md bg-black/20 px-2 py-0.5 font-mono text-xs text-white/90">{event.code}</span>
      </div>

      <div className="flex flex-1 flex-col gap-3 p-5">
        <div className="flex items-center justify-between gap-2">
          <CategoryBadge category={event.category} />
          <span className="text-lg font-bold text-slate-900">{formatPrice(event.ticket_price)}</span>
        </div>
        <h3 className="text-lg font-semibold leading-snug text-slate-900">{event.name}</h3>
        <dl className="space-y-1 text-sm text-slate-600">
          <div className="flex items-center gap-2">
            <dt className="sr-only">Venue</dt>
            <span aria-hidden="true">📍</span>
            <dd>{event.venue}</dd>
          </div>
          <div className="flex items-center gap-2">
            <dt className="sr-only">Date</dt>
            <span aria-hidden="true">🗓️</span>
            <dd>{formatDateTime(event.date_time)}</dd>
          </div>
        </dl>
        <p className={`text-sm font-medium ${event.sold_out ? 'text-rose-600' : lowStock ? 'text-amber-600' : 'text-emerald-600'}`}>
          {event.sold_out ? 'No seats left' : `${event.seats_available} seats left`}
        </p>

        <div className="mt-auto pt-2">
          <button className="btn-primary w-full" disabled={Boolean(unavailableReason)} onClick={() => onBook(event)}>
            {unavailableReason || 'Book tickets'}
          </button>
          {isAdmin && (
            <div className="mt-2 grid grid-cols-3 gap-2">
              <button className="btn-secondary px-2 text-xs" onClick={() => onEdit(event)}>
                Edit
              </button>
              <button className="btn-secondary px-2 text-xs" onClick={() => onAddSeats(event)}>
                Add seats
              </button>
              <button className="btn px-2 text-xs text-rose-600 ring-1 ring-rose-200 hover:bg-rose-50" onClick={() => onDelete(event)}>
                Delete
              </button>
            </div>
          )}
        </div>
      </div>
    </article>
  )
}
