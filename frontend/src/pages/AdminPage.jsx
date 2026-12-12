import { useCallback, useEffect, useState } from 'react'
import { eventsApi } from '../api/endpoints'
import { CategoryBadge, EmptyState, ErrorMessage, Spinner } from '../components/ui'
import { useEventAdminActions } from '../components/useEventAdminActions'
import { formatDateTime, formatPrice } from '../utils/format'

/** Admin console: every event (past included) with create, edit, add seats and delete. */
export default function AdminPage() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    setError('')
    try {
      setEvents(await eventsApi.search('include_past=true'))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const admin = useEventAdminActions(load)
  const upcoming = events.filter((e) => !e.has_started)
  const totalSeats = upcoming.reduce((sum, e) => sum + e.seats_available, 0)

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Manage events</h1>
          <p className="text-sm text-slate-500">Create, edit and delete events, and add seats.</p>
        </div>
        <button className="btn-primary" onClick={admin.openCreate}>
          + New event
        </button>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        {[
          ['Total events', events.length],
          ['Upcoming', upcoming.length],
          ['Open seats (upcoming)', totalSeats],
        ].map(([label, value]) => (
          <div key={label} className="card p-5">
            <p className="text-sm text-slate-500">{label}</p>
            <p className="mt-1 text-3xl font-bold text-slate-900">{value}</p>
          </div>
        ))}
      </div>

      <ErrorMessage>{error}</ErrorMessage>

      {loading ? (
        <Spinner label="Loading events" />
      ) : events.length === 0 ? (
        <EmptyState title="No events yet" message="Create the first event to get started." />
      ) : (
        <div className="card overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3">Event</th>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3">Category</th>
                <th className="px-4 py-3 text-right">Price</th>
                <th className="px-4 py-3 text-right">Seats</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {events.map((event) => (
                <tr key={event.id} className={event.has_started ? 'bg-slate-50/60 text-slate-400' : ''}>
                  <td className="px-4 py-3">
                    <p className="font-semibold text-slate-900">{event.name}</p>
                    <p className="text-xs text-slate-500">
                      {event.code} · {event.venue}
                    </p>
                  </td>
                  <td className="whitespace-nowrap px-4 py-3">
                    {formatDateTime(event.date_time)}
                    {event.has_started && <span className="ml-2 rounded bg-slate-200 px-1.5 text-xs text-slate-600">past</span>}
                  </td>
                  <td className="px-4 py-3">
                    <CategoryBadge category={event.category} />
                  </td>
                  <td className="px-4 py-3 text-right">{formatPrice(event.ticket_price)}</td>
                  <td className={`px-4 py-3 text-right font-semibold ${event.sold_out ? 'text-rose-600' : ''}`}>{event.seats_available}</td>
                  <td className="whitespace-nowrap px-4 py-3 text-right">
                    <div className="inline-flex gap-1">
                      <button className="btn-secondary px-2 py-1 text-xs" onClick={() => admin.openEdit(event)}>
                        Edit
                      </button>
                      <button className="btn-secondary px-2 py-1 text-xs" disabled={event.has_started} onClick={() => admin.openAddSeats(event)}>
                        Add seats
                      </button>
                      <button className="btn px-2 py-1 text-xs text-rose-600 ring-1 ring-rose-200 hover:bg-rose-50" onClick={() => admin.openDelete(event)}>
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {admin.modal}
    </div>
  )
}
