import type { TableData, ForeignKey } from '../types'
import RecordFormField from './RecordFormField'
import './Modal.css'

interface EditRecordModalProps {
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

export default function EditRecordModal({
  record,
  table,
  region,
  loading,
  foreignKeys,
  relatedData,
  onFieldChange,
  onSave,
  onCancel,
}: EditRecordModalProps) {
  const getForeignKeyInfo = (fieldName: string): ForeignKey | null => {
    if (!foreignKeys[table]) return null
    return foreignKeys[table].find(fk => fk.column === fieldName) || null
  }

  const isPrimaryKey = (fieldName: string): boolean => {
    const tableNameId = table.toLowerCase().slice(0, -1) + 'id'
    return fieldName.toLowerCase() === tableNameId && typeof record[fieldName] === 'number'
  }

  return (
    <div className="modal-overlay" onClick={onCancel}>
      <div className="modal-content" onClick={e => e.stopPropagation()}>
        <h2>Edit Record</h2>
        <form
          onSubmit={e => {
            e.preventDefault()
            onSave()
          }}
        >
          {Object.entries(record).map(([key, value]) => {
            const fkInfo = getForeignKeyInfo(key)
            const isPk = isPrimaryKey(key)

            return (
              <RecordFormField
                key={key}
                fieldName={key}
                value={value}
                table={table}
                isPrimaryKey={isPk}
                foreignKey={fkInfo}
                relatedData={fkInfo ? relatedData[fkInfo.references_table] : undefined}
                onChange={newValue => onFieldChange(key, newValue)}
              />
            )
          })}
          <div className="form-actions">
            <button type="submit" disabled={loading}>
              {loading ? 'Updating...' : 'Update'}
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

