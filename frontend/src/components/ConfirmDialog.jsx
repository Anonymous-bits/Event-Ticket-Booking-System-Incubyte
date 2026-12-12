import { useState } from 'react'
import Modal from './Modal'
import { ErrorMessage } from './ui'

/** Asks the user to confirm a destructive action, showing any error it returns. */
export default function ConfirmDialog({ title, message, confirmLabel, cancelLabel = 'Go back', onConfirm, onClose }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function handleConfirm() {
    setBusy(true)
    setError('')
    try {
      await onConfirm()
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <Modal title={title} onClose={onClose} size="max-w-md">
      <p className="text-sm text-slate-600">{message}</p>
      <div className="mt-4">
        <ErrorMessage>{error}</ErrorMessage>
      </div>
      <div className="mt-6 flex justify-end gap-2">
        <button className="btn-secondary" onClick={onClose}>
          {cancelLabel}
        </button>
        <button className="btn-danger" onClick={handleConfirm} disabled={busy}>
          {confirmLabel}
        </button>
      </div>
    </Modal>
  )
}
