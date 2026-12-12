import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { eventsApi } from '../api/endpoints'
import { admin, makeEvent, renderWithProviders } from '../test/utils'
import AdminPage from './AdminPage'

vi.mock('../api/endpoints', () => ({
  eventsApi: { search: vi.fn(), remove: vi.fn(), addSeats: vi.fn(), update: vi.fn(), create: vi.fn() },
}))

const events = [
  makeEvent(),
  makeEvent({ id: 'e2', code: 'OLD-1', name: 'Old Show', has_started: true, seats_available: 3 }),
]

describe('AdminPage', () => {
  beforeEach(() => {
    Object.values(eventsApi).forEach((fn) => fn.mockReset())
    eventsApi.search.mockResolvedValue(events)
  })

  it('lists every event including past ones with summary stats', async () => {
    renderWithProviders(<AdminPage />, { user: admin })

    expect(await screen.findByText('Old Show')).toBeInTheDocument()
    expect(eventsApi.search).toHaveBeenCalledWith('include_past=true')
    expect(screen.getByText('Total events').nextSibling).toHaveTextContent('2')
    expect(screen.getByText('Upcoming').nextSibling).toHaveTextContent('1')
  })

  it('does not allow adding seats to past events', async () => {
    renderWithProviders(<AdminPage />, { user: admin })

    const row = (await screen.findByText('Old Show')).closest('tr')

    expect(within(row).getByRole('button', { name: 'Add seats' })).toBeDisabled()
  })

  it('deletes an event after confirmation and reloads the list', async () => {
    eventsApi.remove.mockResolvedValue(null)
    renderWithProviders(<AdminPage />, { user: admin })

    const row = (await screen.findByText('Rock Night')).closest('tr')
    await userEvent.click(within(row).getByRole('button', { name: 'Delete' }))
    await userEvent.click(screen.getByRole('button', { name: 'Delete event' }))

    expect(eventsApi.remove).toHaveBeenCalledWith('e1')
    expect(await screen.findByText('Event "Rock Night" deleted')).toBeInTheDocument()
    expect(eventsApi.search).toHaveBeenCalledTimes(2)
  })

  it('adds seats from the table', async () => {
    eventsApi.addSeats.mockResolvedValue(makeEvent({ seats_available: 150 }))
    renderWithProviders(<AdminPage />, { user: admin })

    const row = (await screen.findByText('Rock Night')).closest('tr')
    await userEvent.click(within(row).getByRole('button', { name: 'Add seats' }))
    await userEvent.type(screen.getByLabelText(/seats to add/i), '50')
    await userEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Add seats' }))

    expect(await screen.findByText('Rock Night now has 150 seats')).toBeInTheDocument()
  })
})
