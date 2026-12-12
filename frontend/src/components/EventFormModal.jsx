import { useState } from 'react'
import { eventsApi } from '../api/endpoints'
import { fromDateTimeLocalValue, toDateTimeLocalValue } from '../utils/format'
import { validateEventForm } from '../utils/validation'
import Modal from './Modal'
import { CATEGORIES, ErrorMessage, Field } from './ui'

const EMPTY_FORM = { code: '', name: '', venue: '', category: '', date_time: '', ticket_price: '', seats_available: '' }

function toForm(event) {
  if (!event) return EMPTY_FORM
  return {
    code: event.code,
    name: event.name,
    venue: event.venue,
    category: event.category,
    date_time: toDateTimeLocalValue(event.date_time),
    ticket_price: String(event.ticket_price),
    seats_available: String(event.seats_available),
  }
}

/** Converts form strings into the typed payload the API expects. */
function toPayload(form) {
  return {
    code: form.code.trim().toUpperCase(),
    name: form.name.trim(),
    venue: form.venue.trim(),
    category: form.category,
    date_time: fromDateTimeLocalValue(form.date_time),
    ticket_price: Number(form.ticket_price),
    seats_available: Number(form.seats_available),
  }
}

/** Only send what changed, so an unchanged code never trips the uniqueness check. */
function changedFields(payload, original) {
  const before = toPayload(toForm(original))
  return Object.fromEntries(
    Object.entries(payload).filter(([key, value]) =>
      key === 'date_time' ? new Date(value).getTime() !== new Date(before[key]).getTime() : value !== before[key],
    ),
  )
}

/** Admin form to create a new event or edit an existing one. */
export default function EventFormModal({ event, onClose, onSaved }) {
  const isEdit = Boolean(event)
  const [form, setForm] = useState(() => toForm(event))
  const [errors, setErrors] = useState({})
  const [serverError, setServerError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const update = (field) => (e) => setForm((f) => ({ ...f, [field]: e.target.value }))

  async function handleSubmit(e) {
    e.preventDefault()
    const validation = validateEventForm(form)
    setErrors(validation)
    if (Object.keys(validation).length > 0) return

    const payload = toPayload(form)
    const body = isEdit ? changedFields(payload, event) : payload
    if (isEdit && Object.keys(body).length === 0) return onClose()

    setServerError('')
    setSubmitting(true)
    try {
      const saved = isEdit ? await eventsApi.update(event.id, body) : await eventsApi.create(body)
      onSaved(saved)
    } catch (err) {
      setServerError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Modal title={isEdit ? 'Edit event' : 'New event'} onClose={onClose} size="max-w-2xl">
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field id="code" label="Event code" error={errors.code}>
            <input id="code" className="input uppercase" placeholder="ROCK-2030" value={form.code} onChange={update('code')} />
          </Field>
          <Field id="category" label="Category" error={errors.category}>
            <select id="category" className="input capitalize" value={form.category} onChange={update('category')}>
              <option value="">Choose…</option>
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </Field>
          <div className="sm:col-span-2">
            <Field id="name" label="Name" error={errors.name}>
              <input id="name" className="input" placeholder="Rock Night" value={form.name} onChange={update('name')} />
            </Field>
          </div>
          <div className="sm:col-span-2">
            <Field id="venue" label="Venue" error={errors.venue}>
              <input id="venue" className="input" placeholder="Madison Hall" value={form.venue} onChange={update('venue')} />
            </Field>
          </div>
          <Field id="date_time" label="Date and time" error={errors.date_time}>
            <input id="date_time" type="datetime-local" className="input" value={form.date_time} onChange={update('date_time')} />
          </Field>
          <Field id="ticket_price" label="Ticket price" error={errors.ticket_price}>
            <input id="ticket_price" type="number" min="0" step="0.01" inputMode="decimal" className="input" value={form.ticket_price} onChange={update('ticket_price')} />
          </Field>
          <Field id="seats_available" label="Seats available" error={errors.seats_available}>
            <input id="seats_available" type="number" min="0" step="1" inputMode="numeric" className="input" value={form.seats_available} onChange={update('seats_available')} />
          </Field>
        </div>

        <ErrorMessage>{serverError}</ErrorMessage>

        <div className="flex justify-end gap-2 pt-2">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Discard
          </button>
          <button type="submit" className="btn-primary" disabled={submitting}>
            {submitting ? 'Saving…' : isEdit ? 'Save changes' : 'Create event'}
          </button>
        </div>
      </form>
    </Modal>
  )
}
