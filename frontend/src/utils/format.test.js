import { describe, expect, it } from 'vitest'
import { formatPrice, fromDateTimeLocalValue, toDateTimeLocalValue, formatDateTime } from './format'

describe('formatPrice', () => {
  it('formats amounts as currency with two decimals', () => {
    expect(formatPrice(49.99)).toBe('$49.99')
    expect(formatPrice(5)).toBe('$5.00')
  })

  it('shows free events as Free', () => {
    expect(formatPrice(0)).toBe('Free')
  })
})

describe('datetime-local conversion', () => {
  it('round-trips an ISO date through the datetime-local input format', () => {
    const iso = '2030-07-15T19:30:00.000Z'
    const local = toDateTimeLocalValue(iso)

    expect(local).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/)
    expect(fromDateTimeLocalValue(local)).toBe(iso)
  })

  it('returns empty values for empty input', () => {
    expect(toDateTimeLocalValue('')).toBe('')
    expect(fromDateTimeLocalValue('')).toBe('')
  })
})

describe('formatDateTime', () => {
  it('produces a readable date including the year', () => {
    expect(formatDateTime('2030-07-15T19:30:00Z')).toContain('2030')
  })
})
