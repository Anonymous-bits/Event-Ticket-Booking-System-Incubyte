import { Link } from 'react-router-dom'

/** Split-screen layout shared by the login and register pages. */
export default function AuthLayout({ title, subtitle, children, footer }) {
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <div className="relative hidden overflow-hidden bg-gradient-to-br from-brand-700 via-violet-700 to-fuchsia-600 p-12 text-white lg:flex lg:flex-col lg:justify-between">
        <Link to="/" className="text-2xl font-extrabold tracking-tight">
          🎟️ TicketHub
        </Link>
        <div>
          <h2 className="text-4xl font-extrabold leading-tight">Live moments,<br />one click away.</h2>
          <p className="mt-4 max-w-md text-white/80">Discover concerts, conferences, sports and theatre near you and secure your seats in seconds.</p>
        </div>
        <p className="text-sm text-white/60">© {new Date().getFullYear()} TicketHub</p>
        <div className="pointer-events-none absolute -right-24 -top-24 h-96 w-96 rounded-full bg-white/10 blur-3xl" />
      </div>
      <div className="flex items-center justify-center px-6 py-12">
        <div className="w-full max-w-sm">
          <div className="mb-8 lg:hidden">
            <span className="text-2xl font-extrabold text-brand-700">🎟️ TicketHub</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900">{title}</h1>
          <p className="mt-1 text-sm text-slate-500">{subtitle}</p>
          <div className="mt-8">{children}</div>
          <p className="mt-6 text-center text-sm text-slate-600">{footer}</p>
        </div>
      </div>
    </div>
  )
}
