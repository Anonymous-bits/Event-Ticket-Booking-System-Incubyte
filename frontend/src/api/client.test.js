import { describe, expect, it, vi } from 'vitest'
import { ApiError, apiRequest, getErrorMessage, setUnauthorizedHandler } from './client'
import { tokenStore } from './tokenStore'

function mockFetch(status, body) {
  const response = {
    ok: status >= 200 && status < 300,
    status,
    json: vi.fn().mockResolvedValue(body),
  }
  return vi.spyOn(globalThis, 'fetch').mockResolvedValue(response)
}

describe('getErrorMessage', () => {
  it('uses the backend detail string', () => {
    expect(getErrorMessage({ detail: 'Only 5 seats available' }, 400)).toBe('Only 5 seats available')
  })

  it('summarises FastAPI validation errors', () => {
    const body = { detail: [{ loc: ['body', 'tickets'], msg: 'Input should be greater than or equal to 1' }] }

    expect(getErrorMessage(body, 422)).toBe('tickets: Input should be greater than or equal to 1')
  })

  it('falls back to a generic message', () => {
    expect(getErrorMessage(null, 500)).toBe('Something went wrong (HTTP 500)')
  })
})

describe('apiRequest', () => {
  it('sends JSON with the stored bearer token and returns the parsed body', async () => {
    tokenStore.set('abc123')
    const fetchMock = mockFetch(200, { ok: true })

    const result = await apiRequest('/api/events/1/book', { method: 'POST', body: { tickets: 2 } })

    expect(result).toEqual({ ok: true })
    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toBe('http://localhost:8000/api/events/1/book')
    expect(init.method).toBe('POST')
    expect(init.headers.Authorization).toBe('Bearer abc123')
    expect(init.headers['Content-Type']).toBe('application/json')
    expect(JSON.parse(init.body)).toEqual({ tickets: 2 })
  })

  it('returns null for 204 No Content', async () => {
    mockFetch(204, null)

    expect(await apiRequest('/api/events/1', { method: 'DELETE' })).toBeNull()
  })

  it('throws an ApiError with the backend message', async () => {
    mockFetch(409, { detail: "An event with code 'X' already exists" })

    const error = await apiRequest('/api/events', { method: 'POST', body: {} }).catch((e) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(409)
    expect(error.message).toBe("An event with code 'X' already exists")
  })

  it('notifies the unauthorized handler on 401 for authenticated calls', async () => {
    tokenStore.set('expired')
    const handler = vi.fn()
    setUnauthorizedHandler(handler)
    mockFetch(401, { detail: 'Token has expired' })

    await expect(apiRequest('/api/bookings/me')).rejects.toThrow('Token has expired')
    expect(handler).toHaveBeenCalledOnce()
    setUnauthorizedHandler(null)
  })

  it('reports network failures clearly', async () => {
    vi.spyOn(globalThis, 'fetch').mockRejectedValue(new TypeError('Failed to fetch'))

    await expect(apiRequest('/api/events')).rejects.toThrow('Cannot reach the server')
  })
})
