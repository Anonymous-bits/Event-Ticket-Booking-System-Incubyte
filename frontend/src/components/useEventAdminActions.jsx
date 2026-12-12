import { useState } from 'react'
import { eventsApi } from '../api/endpoints'
import { useToast } from '../context/ToastContext'
import AddSeatsModal from './AddSeatsModal'
import ConfirmDialog from './ConfirmDialog'
import EventFormModal from './EventFormModal'

/**
 * Shared admin behaviour (create, edit, add seats, delete) used by the events
 * dashboard and the admin page. Returns action openers and the modal to render.
 */
export function useEventAdminActions(onChanged) {
  const { notify } = useToast()
  const [dialog, setDialog] = useState(null) // { type: 'create' | 'edit' | 'seats' | 'delete', event }
  const close = () => setDialog(null)

  const finish = (message) => {
    close()
    notify(message, 'success')
    onChanged()
  }

  let modal = null
  if (dialog?.type === 'create' || dialog?.type === 'edit') {
    modal = (
      <EventFormModal
        event={dialog.event}
        onClose={close}
        onSaved={(saved) => finish(dialog.type === 'create' ? `Event "${saved.name}" created` : `Event "${saved.name}" updated`)}
      />
    )
  } else if (dialog?.type === 'seats') {
    modal = <AddSeatsModal event={dialog.event} onClose={close} onSaved={(saved) => finish(`${saved.name} now has ${saved.seats_available} seats`)} />
  } else if (dialog?.type === 'delete') {
    modal = (
      <ConfirmDialog
        title="Delete event?"
        message={`"${dialog.event.name}" will be removed. Existing bookings stay in users' history.`}
        confirmLabel="Delete event"
        onClose={close}
        onConfirm={async () => {
          await eventsApi.remove(dialog.event.id)
          finish(`Event "${dialog.event.name}" deleted`)
        }}
      />
    )
  }

  return {
    openCreate: () => setDialog({ type: 'create' }),
    openEdit: (event) => setDialog({ type: 'edit', event }),
    openAddSeats: (event) => setDialog({ type: 'seats', event }),
    openDelete: (event) => setDialog({ type: 'delete', event }),
    modal,
  }
}
