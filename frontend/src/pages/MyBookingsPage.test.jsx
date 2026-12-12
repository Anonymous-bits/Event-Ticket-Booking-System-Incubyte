import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { bookingsApi } from '../api/endpoints'
import { makeBooking, renderWithProviders } from '../test/utils'
import MyBookingsPage from './MyBookingsPage'

vi.mock('../api/endpoints', () => ({ bookingsApi: { mine: vi.fn(), cancel: vi.fn() } }))

describe('MyBookingsPage', () => {
  beforeEach(() => {
    bookingsApi.mine.mockReset()
    bookingsApi.cancel.mockReset()
  })

  it('lists the bookings with their totals and status', async () => {
    bookingsApi.mine.mockResolvedValue([makeBooking()])

    renderWithProviders(<MyBookingsPage />)

    const row = await screen.findByTestId('booking-b1')
    expect(within(row).getByText('Rock Night')).toBeInTheDocument()
    expect(within(row).getByText('$99.98')).toBeInTheDocument()
    expect(within(row).getByText(/confirmed/i)).toBeInTheDocument()
  })

  it('only offers Cancel for bookings that can still be cancelled', async () => {
    bookingsApi.mine.mockResolvedValue([
      makeBooking({ id: 'b1' }),
      makeBooking({ id: 'b2', can_cancel: false, status: 'cancelled' }),
      makeBooking({ id: 'b3', can_cancel: false }),
    ])

    renderWithProviders(<MyBookingsPage />)

    expect(within(await screen.findByTestId('booking-b1')).getByRole('button', { name: /cancel/i })).toBeEnabled()
    expect(within(screen.getByTestId('booking-b2')).queryByRole('button', { name: /cancel/i })).toBeNull()
    expect(within(screen.getByTestId('booking-b3')).queryByRole('button', { name: /cancel/i })).toBeNull()
  })

  it('cancels a booking after confirmation', async () => {
    bookingsApi.mine.mockResolvedValue([makeBooking()])
    bookingsApi.cancel.mockResolvedValue(makeBooking({ status: 'cancelled', can_cancel: false }))
    renderWithProviders(<MyBookingsPage />)

    await userEvent.click(within(await screen.findByTestId('booking-b1')).getByRole('button', { name: /cancel/i }))
    await userEvent.click(screen.getByRole('button', { name: /yes, cancel booking/i }))

    expect(bookingsApi.cancel).toHaveBeenCalledWith('b1')
    expect(await within(screen.getByTestId('booking-b1')).findByText(/cancelled/i)).toBeInTheDocument()
  })

  it('shows an empty state when there are no bookings', async () => {
    bookingsApi.mine.mockResolvedValue([])

    renderWithProviders(<MyBookingsPage />)

    expect(await screen.findByText(/no bookings yet/i)).toBeInTheDocument()
  })
})
