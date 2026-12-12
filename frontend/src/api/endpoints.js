/** One function per backend endpoint, so components never build URLs themselves. */

import { apiRequest } from './client'

export const authApi = {
  register: (data) => apiRequest('/api/auth/register', { method: 'POST', body: data }),
  login: (data) => apiRequest('/api/auth/login', { method: 'POST', body: data }),
  me: () => apiRequest('/api/auth/me'),
}

export const eventsApi = {
  listUpcoming: () => apiRequest('/api/events'),
  search: (query) => apiRequest(`/api/events/search${query ? `?${query}` : ''}`),
  get: (id) => apiRequest(`/api/events/${id}`),
  create: (data) => apiRequest('/api/events', { method: 'POST', body: data }),
  update: (id, data) => apiRequest(`/api/events/${id}`, { method: 'PUT', body: data }),
  remove: (id) => apiRequest(`/api/events/${id}`, { method: 'DELETE' }),
  addSeats: (id, seats) => apiRequest(`/api/events/${id}/add-seats`, { method: 'POST', body: { seats } }),
  book: (id, tickets) => apiRequest(`/api/events/${id}/book`, { method: 'POST', body: { tickets } }),
}

export const bookingsApi = {
  mine: () => apiRequest('/api/bookings/me'),
  cancel: (id) => apiRequest(`/api/bookings/${id}/cancel`, { method: 'POST' }),
}
