import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError } from '../api/client'
import { eventsApi } from '../api/endpoints'
import { admin, makeEvent, renderWithProviders } from '../test/utils'
import EventFormModal from './EventFormModal'

vi.mock('../api/endpoints', () => ({ eventsApi: { create: vi.fn(), update: vi.fn() } }))

async function fillForm() {
  await userEvent.type(screen.getByLabelText(/event code/i), 'JAZZ-1')
  await userEvent.type(screen.getByLabelText(/^name/i), 'Jazz Evening')
  await userEvent.type(screen.getByLabelText(/venue/i), 'Blue Note')
  await userEvent.selectOptions(screen.getByLabelText(/category/i), 'concert')
  await userEvent.type(screen.getByLabelText(/date and time/i), '2030-08-01T20:00')
  await userEvent.type(screen.getByLabelText(/ticket price/i), '25.50')
  await userEvent.type(screen.getByLabelText(/seats available/i), '40')
}

describe('EventFormModal', () => {
  beforeEach(() => {
    eventsApi.create.mockReset()
    eventsApi.update.mockReset()
  })

  it('creates an event with correctly typed values', async () => {
    eventsApi.create.mockResolvedValue(makeEvent())
    const onSaved = vi.fn()
    renderWithProviders(<EventFormModal onClose={vi.fn()} onSaved={onSaved} />, { user: admin })

    await fillForm()
    await userEvent.click(screen.getByRole('button', { name: /create event/i }))

    expect(eventsApi.create).toHaveBeenCalledWith({
      code: 'JAZZ-1',
      name: 'Jazz Evening',
      venue: 'Blue Note',
      category: 'concert',
      date_time: new Date('2030-08-01T20:00').toISOString(),
      ticket_price: 25.5,
      seats_available: 40,
    })
    expect(onSaved).toHaveBeenCalled()
  })

  it('shows field errors instead of submitting an incomplete form', async () => {
    renderWithProviders(<EventFormModal onClose={vi.fn()} onSaved={vi.fn()} />, { user: admin })

    await userEvent.click(screen.getByRole('button', { name: /create event/i }))

    expect(screen.getAllByText('This field is required')).toHaveLength(3)
    expect(eventsApi.create).not.toHaveBeenCalled()
  })

  it('shows a duplicate code error from the backend', async () => {
    eventsApi.create.mockRejectedValue(new ApiError(409, "An event with code 'JAZZ-1' already exists"))
    renderWithProviders(<EventFormModal onClose={vi.fn()} onSaved={vi.fn()} />, { user: admin })

    await fillForm()
    await userEvent.click(screen.getByRole('button', { name: /create event/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent("An event with code 'JAZZ-1' already exists")
  })

  it('pre-fills the form and sends only changed fields when editing', async () => {
    eventsApi.update.mockResolvedValue(makeEvent({ name: 'Rock Night Deluxe' }))
    renderWithProviders(<EventFormModal event={makeEvent()} onClose={vi.fn()} onSaved={vi.fn()} />, { user: admin })

    const name = screen.getByLabelText(/^name/i)
    expect(name).toHaveValue('Rock Night')
    await userEvent.clear(name)
    await userEvent.type(name, 'Rock Night Deluxe')
    await userEvent.click(screen.getByRole('button', { name: /save changes/i }))

    expect(eventsApi.update).toHaveBeenCalledWith('e1', { name: 'Rock Night Deluxe' })
  })
})
