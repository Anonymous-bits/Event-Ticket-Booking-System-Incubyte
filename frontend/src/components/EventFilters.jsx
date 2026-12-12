import { useState } from 'react'
import { EMPTY_FILTERS, hasActiveFilters } from '../utils/search'
import { CATEGORIES } from './ui'

/** Search and filter panel for the events dashboard. */
export default function EventFilters({ onSearch, onReset }) {
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [showMore, setShowMore] = useState(false)

  const update = (field) => (e) =>
    setFilters((f) => ({ ...f, [field]: e.target.type === 'checkbox' ? e.target.checked : e.target.value }))

  function handleSubmit(e) {
    e.preventDefault()
    onSearch(filters)
  }

  function handleReset() {
    setFilters(EMPTY_FILTERS)
    onReset()
  }

  return (
    <form onSubmit={handleSubmit} className="card p-4 sm:p-5" role="search">
      <div className="grid gap-3 md:grid-cols-[1fr_1fr_180px_auto]">
        <div>
          <label htmlFor="f-name" className="label">
            Search by name
          </label>
          <input id="f-name" className="input" placeholder="e.g. Rock Night" value={filters.name} onChange={update('name')} />
        </div>
        <div>
          <label htmlFor="f-venue" className="label">
            Venue
          </label>
          <input id="f-venue" className="input" placeholder="e.g. Madison Hall" value={filters.venue} onChange={update('venue')} />
        </div>
        <div>
          <label htmlFor="f-category" className="label">
            Category
          </label>
          <select id="f-category" className="input capitalize" value={filters.category} onChange={update('category')}>
            <option value="">All categories</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-end gap-2">
          <button type="submit" className="btn-primary w-full md:w-auto">
            Search
          </button>
          {hasActiveFilters(filters) && (
            <button type="button" className="btn-secondary" onClick={handleReset}>
              Clear
            </button>
          )}
        </div>
      </div>

      <button type="button" className="mt-3 text-sm font-medium text-brand-600 hover:text-brand-700" onClick={() => setShowMore((v) => !v)} aria-expanded={showMore}>
        {showMore ? 'Fewer filters' : 'More filters (dates, price)'}
      </button>

      {showMore && (
        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          <div>
            <label htmlFor="f-from" className="label">
              From date
            </label>
            <input id="f-from" type="date" className="input" value={filters.dateFrom} onChange={update('dateFrom')} />
          </div>
          <div>
            <label htmlFor="f-to" className="label">
              To date
            </label>
            <input id="f-to" type="date" className="input" value={filters.dateTo} onChange={update('dateTo')} />
          </div>
          <div>
            <label htmlFor="f-min" className="label">
              Min price
            </label>
            <input id="f-min" type="number" min="0" step="0.01" className="input" value={filters.minPrice} onChange={update('minPrice')} />
          </div>
          <div>
            <label htmlFor="f-max" className="label">
              Max price
            </label>
            <input id="f-max" type="number" min="0" step="0.01" className="input" value={filters.maxPrice} onChange={update('maxPrice')} />
          </div>
          <label className="flex items-center gap-2 self-end pb-2 text-sm text-slate-700">
            <input type="checkbox" className="h-4 w-4 rounded border-slate-300 text-brand-600" checked={filters.includePast} onChange={update('includePast')} />
            Include past events
          </label>
        </div>
      )}
    </form>
  )
}
