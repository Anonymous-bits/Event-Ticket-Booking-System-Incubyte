/** Turns the filter form state into the query string expected by GET /api/events/search. */

export const EMPTY_FILTERS = Object.freeze({
  name: '',
  venue: '',
  category: '',
  dateFrom: '',
  dateTo: '',
  minPrice: '',
  maxPrice: '',
  includePast: false,
})

// Calendar dates are interpreted in the user's time zone, covering the whole day.
const startOfDay = (date) => new Date(`${date}T00:00:00`).toISOString()
const endOfDay = (date) => new Date(`${date}T23:59:59.999`).toISOString()

export function buildSearchQuery(filters) {
  const params = new URLSearchParams()
  const add = (key, value) => {
    const text = String(value ?? '').trim()
    if (text) params.set(key, text)
  }
  add('name', filters.name)
  add('venue', filters.venue)
  add('category', filters.category)
  if (filters.dateFrom) params.set('date_from', startOfDay(filters.dateFrom))
  if (filters.dateTo) params.set('date_to', endOfDay(filters.dateTo))
  add('min_price', filters.minPrice)
  add('max_price', filters.maxPrice)
  if (filters.includePast) params.set('include_past', 'true')
  return params.toString()
}

export function hasActiveFilters(filters) {
  return Object.entries(filters).some(([key, value]) => value !== EMPTY_FILTERS[key])
}
