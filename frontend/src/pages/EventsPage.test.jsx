import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { eventsApi } from '../api/endpoints'
import { admin, makeEvent, renderWithProviders } from '../test/utils'
import EventsPage from './EventsPage'

vi.mock('../api/endpoints', () => ({
  eventsApi: {
    listUpcoming: vi.fn(),
    search: vi.fn(),
    book: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
    remove: vi.fn(),
    addSeats: vi.fn(),
  },
}))

describe('EventsPage', () => {
  beforeEach(() => {
    Object.values(eventsApi).forEach((fn) => fn.mockReset())
  })

  it('shows the upcoming events', async () => {
    eventsApi.listUpcoming.mockResolvedValue([makeEvent(), makeEvent({ id: 'e2', name: 'Jazz Evening' })])

    renderWithProviders(<EventsPage />)

    expect(await screen.findByText('Rock Night')).toBeInTheDocument()
    expect(screen.getByText('Jazz Evening')).toBeInTheDocument()
  })

  it('searches with the chosen filters', async () => {
    eventsApi.listUpcoming.mockResolvedValue([makeEvent()])
    eventsApi.search.mockResolvedValue([makeEvent({ id: 'e9', name: 'Cup Final', category: 'sports' })])
    renderWithProviders(<EventsPage />)
    await screen.findByText('Rock Night')

    await userEvent.type(screen.getByLabelText(/search by name/i), 'cup')
    await userEvent.selectOptions(screen.getByLabelText(/category/i), 'sports')
    await userEvent.click(screen.getByRole('button', { name: /^search$/i }))

    expect(eventsApi.search).toHaveBeenCalledWith('name=cup&category=sports')
    expect(await screen.findByText('Cup Final')).toBeInTheDocument()
  })

  it('shows a friendly message when nothing matches', async () => {
    eventsApi.listUpcoming.mockResolvedValue([])

    renderWithProviders(<EventsPage />)

    expect(await screen.findByText(/no events found/i)).toBeInTheDocument()
  })

  it('lets admins open the new event form', async () => {
    eventsApi.listUpcoming.mockResolvedValue([])
    renderWithProviders(<EventsPage />, { user: admin })

    await userEvent.click(await screen.findByRole('button', { name: /new event/i }))

    expect(screen.getByRole('dialog', { name: /new event/i })).toBeInTheDocument()
  })

  it('does not show admin controls to regular users', async () => {
    eventsApi.listUpcoming.mockResolvedValue([makeEvent()])
    renderWithProviders(<EventsPage />)

    await screen.findByText('Rock Night')

    expect(screen.queryByRole('button', { name: /new event/i })).toBeNull()
  })
})
