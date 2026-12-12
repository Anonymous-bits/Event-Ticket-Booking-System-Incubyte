import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { admin, makeEvent, renderWithProviders } from '../test/utils'
import EventCard from './EventCard'

describe('EventCard', () => {
  it('shows the event details', () => {
    renderWithProviders(<EventCard event={makeEvent()} onBook={vi.fn()} />)

    expect(screen.getByRole('heading', { name: 'Rock Night' })).toBeInTheDocument()
    expect(screen.getByText('Madison Hall')).toBeInTheDocument()
    expect(screen.getByText('$49.99')).toBeInTheDocument()
    expect(screen.getByText('100 seats left')).toBeInTheDocument()
    expect(screen.getByText(/concert/i)).toBeInTheDocument()
  })

  it('calls onBook when Book is clicked', async () => {
    const onBook = vi.fn()
    const event = makeEvent()
    renderWithProviders(<EventCard event={event} onBook={onBook} />)

    await userEvent.click(screen.getByRole('button', { name: /book tickets/i }))

    expect(onBook).toHaveBeenCalledWith(event)
  })

  it('disables booking when the event is sold out', () => {
    renderWithProviders(<EventCard event={makeEvent({ sold_out: true, seats_available: 0 })} onBook={vi.fn()} />)

    expect(screen.getByRole('button', { name: /sold out/i })).toBeDisabled()
  })

  it('disables booking when the event has started', () => {
    renderWithProviders(<EventCard event={makeEvent({ has_started: true })} onBook={vi.fn()} />)

    expect(screen.getByRole('button', { name: /event started/i })).toBeDisabled()
  })

  it('hides admin actions from regular users', () => {
    renderWithProviders(<EventCard event={makeEvent()} onBook={vi.fn()} />)

    expect(screen.queryByRole('button', { name: /edit/i })).not.toBeInTheDocument()
  })

  it('shows edit, add seats and delete actions to admins', async () => {
    const handlers = { onEdit: vi.fn(), onAddSeats: vi.fn(), onDelete: vi.fn() }
    renderWithProviders(<EventCard event={makeEvent()} onBook={vi.fn()} isAdmin {...handlers} />, { user: admin })

    await userEvent.click(screen.getByRole('button', { name: /edit/i }))
    await userEvent.click(screen.getByRole('button', { name: /add seats/i }))
    await userEvent.click(screen.getByRole('button', { name: /delete/i }))

    expect(handlers.onEdit).toHaveBeenCalled()
    expect(handlers.onAddSeats).toHaveBeenCalled()
    expect(handlers.onDelete).toHaveBeenCalled()
  })
})
