import { useState } from 'react'
import { eventsApi } from '../api/endpoints'
import { validateSeatsToAdd } from '../utils/validation'
import Modal from './Modal'
import { ErrorMessage } from './ui'

/** Admin dialog to add seats to an event. */
export default function AddSeatsModal({ event, onClose, onSaved }) {
  const [seats, setSeats] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    const validationError = validateSeatsToAdd(seats)
    if (validationError) return setError(validationError)
    setError('')
    setSubmitting(true)
    try {
      onSaved(await eventsApi.addSeats(event.id, Number(seats)))
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Modal title={`Seats for ${event.name}`} onClose={onClose} size="max-w-md">
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        <p className="text-sm text-slate-600">
          Currently <strong>{event.seats_available}</strong> seats available.
        </p>
        <div>
          <label htmlFor="seats" className="label">
            Seats to add
          </label>
          <input id="seats" type="number" min="1" step="1" className="input" value={seats} onChange={(e) => setSeats(e.target.value)} />
        </div>
        <ErrorMessage>{error}</ErrorMessage>
        <div className="flex justify-end gap-2">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Discard
          </button>
          <button type="submit" className="btn-primary" disabled={submitting}>
            Add seats
          </button>
        </div>
      </form>
    </Modal>
  )
}
