import type { TableData, ForeignKey } from '../types'
import RecordFormField from './RecordFormField'
import './Modal.css'

interface CreateRecordModalProps {
  record: TableData
  table: string
  region: string
  loading: boolean
  foreignKeys: Record<string, ForeignKey[]>
  relatedData: Record<string, TableData[]>
  onFieldChange: (field: string, value: any) => void
  onSave: () => void
  onCancel: () => void
}

export default function CreateRecordModal({
  record,
  table,
  region,
  loading,
  foreignKeys,
  relatedData,
  onFieldChange,
  onSave,
  onCancel,
}: CreateRecordModalProps) {
  const getForeignKeyInfo = (fieldName: string): ForeignKey | null => {
    if (!foreignKeys[table]) return null
    return foreignKeys[table].find(fk => fk.column === fieldName) || null
  }

  return (
    <div className="modal-overlay" onClick={onCancel}>
      <div className="modal-content" onClick={e => e.stopPropagation()}>
        <h2>Create New Record</h2>
        <form
          onSubmit={e => {
            e.preventDefault()
            onSave()
          }}
        >
          {Object.entries(record).map(([key, value]) => {
            const tableNameId = table.toLowerCase().slice(0, -1) + 'id'
            const isPrimaryKey = key.toLowerCase() === tableNameId && typeof value === 'number'
            if (isPrimaryKey) {
              return null
            }

            const fkInfo = getForeignKeyInfo(key)

            return (
              <RecordFormField
                key={key}
                fieldName={key}
                value={value}
                table={table}
                isPrimaryKey={false}
                foreignKey={fkInfo}
                relatedData={fkInfo ? relatedData[fkInfo.references_table] : undefined}
                onChange={newValue => onFieldChange(key, newValue)}
              />
            )
          })}
          <div className="form-actions">
            <button type="submit" disabled={loading}>
              {loading ? 'Creating...' : 'Create'}
            </button>
            <button type="button" onClick={onCancel}>
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

