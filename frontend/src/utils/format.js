/** Display helpers shared by the UI. */

const CURRENCY = import.meta.env.VITE_CURRENCY || 'USD'
const LOCALE = import.meta.env.VITE_LOCALE || 'en-US'

const priceFormatter = new Intl.NumberFormat(LOCALE, { style: 'currency', currency: CURRENCY })

export function formatPrice(amount) {
  const value = Number(amount)
  return value === 0 ? 'Free' : priceFormatter.format(value)
}

export function formatDateTime(iso) {
  return new Date(iso).toLocaleString(LOCALE, {
    weekday: 'short',
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function formatDateParts(iso) {
  const date = new Date(iso)
  return {
    day: date.toLocaleString(LOCALE, { day: '2-digit' }),
    month: date.toLocaleString(LOCALE, { month: 'short' }).toUpperCase(),
    time: date.toLocaleString(LOCALE, { hour: '2-digit', minute: '2-digit' }),
  }
}

const pad = (n) => String(n).padStart(2, '0')

/** ISO string -> value for <input type="datetime-local"> in the user's local time. */
export function toDateTimeLocalValue(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

/** Value from <input type="datetime-local"> (local time) -> UTC ISO string for the API. */
export function fromDateTimeLocalValue(value) {
  if (!value) return ''
  return new Date(value).toISOString()
}
