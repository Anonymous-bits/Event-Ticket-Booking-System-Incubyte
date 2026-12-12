import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError } from '../api/client'
import { eventsApi } from '../api/endpoints'
import { makeBooking, makeEvent, renderWithProviders } from '../test/utils'
import BookingModal from './BookingModal'

vi.mock('../api/endpoints', () => ({ eventsApi: { book: vi.fn() } }))

describe('BookingModal', () => {
  beforeEach(() => {
    eventsApi.book.mockReset()
  })

  it('shows a live total for the chosen number of tickets', async () => {
    renderWithProviders(<BookingModal event={makeEvent({ ticket_price: 20 })} onClose={vi.fn()} onBooked={vi.fn()} />)

    const input = screen.getByLabelText(/number of tickets/i)
    await userEvent.clear(input)
    await userEvent.type(input, '3')

    expect(screen.getByTestId('booking-total')).toHaveTextContent('$60.00')
  })

  it('books the tickets and reports success', async () => {
    const booking = makeBooking({ tickets: 2 })
    eventsApi.book.mockResolvedValue(booking)
    const onBooked = vi.fn()
    renderWithProviders(<BookingModal event={makeEvent()} onClose={vi.fn()} onBooked={onBooked} />)

    const input = screen.getByLabelText(/number of tickets/i)
    await userEvent.clear(input)
    await userEvent.type(input, '2')
    await userEvent.click(screen.getByRole('button', { name: /confirm booking/i }))

    expect(eventsApi.book).toHaveBeenCalledWith('e1', 2)
    expect(onBooked).toHaveBeenCalledWith(booking)
  })

  it('validates the ticket count before calling the API', async () => {
    renderWithProviders(<BookingModal event={makeEvent({ seats_available: 3 })} onClose={vi.fn()} onBooked={vi.fn()} />)

    const input = screen.getByLabelText(/number of tickets/i)
    await userEvent.clear(input)
    await userEvent.type(input, '5')
    await userEvent.click(screen.getByRole('button', { name: /confirm booking/i }))

    expect(screen.getByRole('alert')).toHaveTextContent('Only 3 seats available')
    expect(eventsApi.book).not.toHaveBeenCalled()
  })

  it('shows the error returned by the backend', async () => {
    eventsApi.book.mockRejectedValue(new ApiError(400, 'Event is sold out'))
    renderWithProviders(<BookingModal event={makeEvent()} onClose={vi.fn()} onBooked={vi.fn()} />)

    await userEvent.click(screen.getByRole('button', { name: /confirm booking/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Event is sold out')
  })
})
