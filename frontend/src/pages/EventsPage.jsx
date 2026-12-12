import { useCallback, useEffect, useState } from 'react'
import { eventsApi } from '../api/endpoints'
import BookingModal from '../components/BookingModal'
import EventCard from '../components/EventCard'
import EventFilters from '../components/EventFilters'
import { EmptyState, ErrorMessage, Spinner } from '../components/ui'
import { useEventAdminActions } from '../components/useEventAdminActions'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'
import { buildSearchQuery } from '../utils/search'

/** Dashboard: upcoming events, search and filters, booking, and admin shortcuts. */
export default function EventsPage() {
  const { user, isAdmin } = useAuth()
  const { notify } = useToast()
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('') // '' means "all upcoming events"
  const [bookingEvent, setBookingEvent] = useState(null)

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setEvents(query ? await eventsApi.search(query) : await eventsApi.listUpcoming())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [query])

  useEffect(() => {
    load()
  }, [load])

  const admin = useEventAdminActions(load)

  function handleBooked(booking) {
    setBookingEvent(null)
    notify(`Booked ${booking.tickets} ticket${booking.tickets > 1 ? 's' : ''} for ${booking.event_name}`, 'success')
    load()
  }

  return (
    <div className="space-y-6">
      <section className="overflow-hidden rounded-3xl bg-gradient-to-br from-brand-700 via-violet-700 to-fuchsia-600 px-6 py-10 text-white shadow-xl sm:px-10">
        <p className="text-sm font-medium text-white/80">Hi {user?.name?.split(' ')[0]} 👋</p>
        <h1 className="mt-1 text-3xl font-extrabold tracking-tight sm:text-4xl">Find your next experience</h1>
        <p className="mt-2 max-w-xl text-white/80">Concerts, conferences, sports and theatre. Pick an event, choose your seats and you are in.</p>
        {isAdmin && (
          <button className="btn mt-6 bg-white text-brand-700 hover:bg-brand-50" onClick={admin.openCreate}>
            + New event
          </button>
        )}
      </section>

      <EventFilters onSearch={(filters) => setQuery(buildSearchQuery(filters))} onReset={() => setQuery('')} />

      <div className="flex items-baseline justify-between">
        <h2 className="text-xl font-bold text-slate-900">{query ? 'Search results' : 'Upcoming events'}</h2>
        {!loading && <span className="text-sm text-slate-500">{events.length} found</span>}
      </div>

      <ErrorMessage>{error}</ErrorMessage>

      {loading ? (
        <Spinner label="Loading events" />
      ) : events.length === 0 ? (
        <EmptyState title="No events found" message={query ? 'Try different filters.' : 'New events will appear here soon.'} />
      ) : (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => (
            <EventCard
              key={event.id}
              event={event}
              onBook={setBookingEvent}
              isAdmin={isAdmin}
              onEdit={admin.openEdit}
              onAddSeats={admin.openAddSeats}
              onDelete={admin.openDelete}
            />
          ))}
        </div>
      )}

      {bookingEvent && <BookingModal event={bookingEvent} onClose={() => setBookingEvent(null)} onBooked={handleBooked} />}
      {admin.modal}
    </div>
  )
}
