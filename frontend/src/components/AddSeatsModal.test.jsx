import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { eventsApi } from '../api/endpoints'
import { admin, makeEvent, renderWithProviders } from '../test/utils'
import AddSeatsModal from './AddSeatsModal'

vi.mock('../api/endpoints', () => ({ eventsApi: { addSeats: vi.fn() } }))

describe('AddSeatsModal', () => {
  it('adds seats to the event', async () => {
    const updated = makeEvent({ seats_available: 150 })
    eventsApi.addSeats.mockResolvedValue(updated)
    const onSaved = vi.fn()
    renderWithProviders(<AddSeatsModal event={makeEvent()} onClose={vi.fn()} onSaved={onSaved} />, { user: admin })

    await userEvent.type(screen.getByLabelText(/seats to add/i), '50')
    await userEvent.click(screen.getByRole('button', { name: /^add seats$/i }))

    expect(eventsApi.addSeats).toHaveBeenCalledWith('e1', 50)
    expect(onSaved).toHaveBeenCalledWith(updated)
  })

  it('rejects invalid seat counts', async () => {
    renderWithProviders(<AddSeatsModal event={makeEvent()} onClose={vi.fn()} onSaved={vi.fn()} />, { user: admin })

    await userEvent.type(screen.getByLabelText(/seats to add/i), '0')
    await userEvent.click(screen.getByRole('button', { name: /^add seats$/i }))

    expect(screen.getByRole('alert')).toHaveTextContent('Add at least 1 seat')
  })
})
