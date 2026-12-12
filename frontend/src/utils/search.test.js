import { describe, expect, it } from 'vitest'
import { buildSearchQuery, EMPTY_FILTERS, hasActiveFilters } from './search'

describe('buildSearchQuery', () => {
  it('omits empty filters', () => {
    expect(buildSearchQuery(EMPTY_FILTERS)).toBe('')
  })

  it('includes text, category and price filters', () => {
    const query = new URLSearchParams(
      buildSearchQuery({ ...EMPTY_FILTERS, name: ' rock ', venue: 'hall', category: 'concert', minPrice: '10', maxPrice: '50' }),
    )

    expect(query.get('name')).toBe('rock')
    expect(query.get('venue')).toBe('hall')
    expect(query.get('category')).toBe('concert')
    expect(query.get('min_price')).toBe('10')
    expect(query.get('max_price')).toBe('50')
  })

  it('turns calendar dates into an inclusive start-of-day / end-of-day range', () => {
    const query = new URLSearchParams(buildSearchQuery({ ...EMPTY_FILTERS, dateFrom: '2030-07-01', dateTo: '2030-07-31' }))

    const from = new Date(query.get('date_from'))
    const to = new Date(query.get('date_to'))
    expect([from.getFullYear(), from.getMonth(), from.getDate(), from.getHours(), from.getMinutes()]).toEqual([2030, 6, 1, 0, 0])
    expect([to.getFullYear(), to.getMonth(), to.getDate(), to.getHours(), to.getMinutes()]).toEqual([2030, 6, 31, 23, 59])
  })

  it('adds include_past only when requested', () => {
    expect(buildSearchQuery({ ...EMPTY_FILTERS, includePast: true })).toBe('include_past=true')
  })
})

describe('hasActiveFilters', () => {
  it('is false for the empty filter set and true once anything is set', () => {
    expect(hasActiveFilters(EMPTY_FILTERS)).toBe(false)
    expect(hasActiveFilters({ ...EMPTY_FILTERS, category: 'sports' })).toBe(true)
  })
})
