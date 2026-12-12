import { describe, expect, it } from 'vitest'
import { validateEventForm, validateSeatsToAdd, validateTickets } from './validation'

describe('validateTickets', () => {
  it('accepts a whole number within the seats available', () => {
    expect(validateTickets('3', 10)).toBeNull()
    expect(validateTickets(10, 10)).toBeNull()
  })

  it.each([
    ['', 'Enter the number of tickets'],
    ['abc', 'Tickets must be a whole number'],
    ['1.5', 'Tickets must be a whole number'],
    ['0', 'Book at least 1 ticket'],
    ['-2', 'Book at least 1 ticket'],
  ])('rejects %j', (value, message) => {
    expect(validateTickets(value, 10)).toBe(message)
  })

  it('rejects more tickets than seats available', () => {
    expect(validateTickets('6', 5)).toBe('Only 5 seats available')
  })
})

describe('validateSeatsToAdd', () => {
  it('requires a whole number of at least 1', () => {
    expect(validateSeatsToAdd('50')).toBeNull()
    expect(validateSeatsToAdd('0')).toBe('Add at least 1 seat')
    expect(validateSeatsToAdd('2.5')).toBe('Seats must be a whole number')
  })
})

describe('validateEventForm', () => {
  const valid = {
    code: 'ROCK-1',
    name: 'Rock Night',
    venue: 'Hall',
    category: 'concert',
    date_time: '2030-07-15T19:30',
    ticket_price: '49.99',
    seats_available: '100',
  }

  it('returns no errors for a valid event', () => {
    expect(validateEventForm(valid)).toEqual({})
  })

  it('reports every missing required field', () => {
    const errors = validateEventForm({ ...valid, code: ' ', name: '', venue: '', date_time: '' })

    expect(Object.keys(errors).sort()).toEqual(['code', 'date_time', 'name', 'venue'])
  })

  it('rejects negative or over-precise prices', () => {
    expect(validateEventForm({ ...valid, ticket_price: '-1' }).ticket_price).toBeTruthy()
    expect(validateEventForm({ ...valid, ticket_price: '1.999' }).ticket_price).toBeTruthy()
  })

  it('rejects fractional or negative seats', () => {
    expect(validateEventForm({ ...valid, seats_available: '1.5' }).seats_available).toBeTruthy()
    expect(validateEventForm({ ...valid, seats_available: '-1' }).seats_available).toBeTruthy()
  })
})
