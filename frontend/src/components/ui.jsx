/** Small presentational building blocks shared across pages. */

export function Spinner({ label = 'Loading' }) {
  return (
    <div className="flex justify-center py-16" role="status" aria-label={label}>
      <div className="h-10 w-10 animate-spin rounded-full border-4 border-brand-100 border-t-brand-600" />
    </div>
  )
}

export function ErrorMessage({ children }) {
  if (!children) return null
  return (
    <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700">
      {children}
    </p>
  )
}

export function EmptyState({ title, message, action }) {
  return (
    <div className="card flex flex-col items-center px-6 py-16 text-center">
      <div className="mb-4 text-5xl" aria-hidden="true">
        🎫
      </div>
      <h3 className="text-lg font-semibold text-slate-900">{title}</h3>
      {message && <p className="mt-1 max-w-md text-sm text-slate-500">{message}</p>}
      {action && <div className="mt-6">{action}</div>}
    </div>
  )
}

export function Field({ id, label, error, children }) {
  return (
    <div>
      <label htmlFor={id} className="label">
        {label}
      </label>
      {children}
      {error && <p className="mt-1 text-xs text-rose-600">{error}</p>}
    </div>
  )
}

const CATEGORY_STYLES = {
  concert: 'bg-fuchsia-100 text-fuchsia-700',
  conference: 'bg-sky-100 text-sky-700',
  sports: 'bg-emerald-100 text-emerald-700',
  theatre: 'bg-amber-100 text-amber-700',
  comedy: 'bg-orange-100 text-orange-700',
  festival: 'bg-pink-100 text-pink-700',
  other: 'bg-slate-100 text-slate-700',
}

export function CategoryBadge({ category }) {
  return (
    <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${CATEGORY_STYLES[category] || CATEGORY_STYLES.other}`}>
      {category}
    </span>
  )
}

export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre', 'comedy', 'festival', 'other']
