import './Modal.css'

interface DeleteConfirmModalProps {
  table: string
  loading: boolean
  onConfirm: () => void
  onCancel: () => void
}

export default function DeleteConfirmModal({
  table,
  loading,
  onConfirm,
  onCancel,
}: DeleteConfirmModalProps) {
  const getCascadeMessage = () => {
    if (table === 'Authors') {
      return ' This will also delete all books by this author and related loans/reviews.'
    }
    if (table === 'Books') {
      return ' This will also delete all loans and reviews for this book.'
    }
    if (table === 'Members') {
      return ' This will also delete all loans and reviews by this member.'
    }
    return ' This action cannot be undone.'
  }

  return (
    <div className="modal-overlay" onClick={onCancel}>
      <div className="modal-content delete-confirm" onClick={e => e.stopPropagation()}>
        <h2>Confirm Delete</h2>
        <p>
          Are you sure you want to delete this record?{getCascadeMessage()}
        </p>
        <div className="form-actions">
          <button className="delete-confirm-btn" onClick={onConfirm} disabled={loading}>
            {loading ? 'Deleting...' : 'Delete'}
          </button>
          <button type="button" onClick={onCancel}>
            Cancel
          </button>
        </div>
      </div>
    </div>
  )
}

