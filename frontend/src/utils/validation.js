/**
 * Client side validation. It mirrors the backend rules so users get instant feedback,
 * but the backend remains the source of truth.
 */

const WHOLE_NUMBER = /^-?\d+$/
const PRICE = /^\d+(\.\d{1,2})?$/

export function validateTickets(value, seatsAvailable) {
  const text = String(value ?? '').trim()
  if (text === '') return 'Enter the number of tickets'
  if (!WHOLE_NUMBER.test(text)) return 'Tickets must be a whole number'
  const tickets = Number(text)
  if (tickets < 1) return 'Book at least 1 ticket'
  if (tickets > seatsAvailable) return `Only ${seatsAvailable} seats available`
  return null
}

export function validateSeatsToAdd(value) {
  const text = String(value ?? '').trim()
  if (!WHOLE_NUMBER.test(text)) return 'Seats must be a whole number'
  if (Number(text) < 1) return 'Add at least 1 seat'
  return null
}

export function validateEventForm(values) {
  const errors = {}
  for (const field of ['code', 'name', 'venue']) {
    if (!String(values[field] ?? '').trim()) errors[field] = 'This field is required'
  }
  if (!values.category) errors.category = 'Choose a category'
  if (!values.date_time) errors.date_time = 'Choose a date and time'

  const price = String(values.ticket_price ?? '').trim()
  if (!PRICE.test(price)) errors.ticket_price = 'Enter a price of 0 or more with up to 2 decimals'

  const seats = String(values.seats_available ?? '').trim()
  if (!/^\d+$/.test(seats)) errors.seats_available = 'Seats must be a whole number of 0 or more'

  return errors
}
