import type { TableData, ForeignKey } from '../types'
import { getDisplayLabel } from '../utils/displayHelpers'
import './RecordFormField.css'

interface RecordFormFieldProps {
  fieldName: string
  value: any
  table: string
  isPrimaryKey: boolean
  foreignKey?: ForeignKey | null
  relatedData?: TableData[]
  onChange: (value: any) => void
}

export default function RecordFormField({
  fieldName,
  value,
  isPrimaryKey,
  foreignKey,
  relatedData,
  onChange,
}: RecordFormFieldProps) {
  if (fieldName.toLowerCase().includes('image') && typeof value === 'object') {
    return null
  }

  if (isPrimaryKey) {
    return (
      <div className="form-field">
        <label>{fieldName}:</label>
        <input type="text" value={value} disabled />
      </div>
    )
  }

  if (foreignKey && relatedData) {
    const idField = foreignKey.references_column
    const selectValue = value ? String(value) : ''
    const isLoading = relatedData.length === 0

    return (
      <div className="form-field">
        <label>{fieldName}:</label>
        <select
          value={selectValue}
          onChange={e => onChange(e.target.value ? parseInt(e.target.value) : '')}
          disabled={isLoading}
        >
          <option value="">Select {foreignKey.references_table.slice(0, -1)}</option>
          {isLoading ? (
            <option value="" disabled>Loading...</option>
          ) : relatedData.length === 0 ? (
            <option value="" disabled>No {foreignKey.references_table} available</option>
          ) : (
            relatedData.map((record: TableData) => (
              <option key={record[idField]} value={record[idField]}>
                {getDisplayLabel(record, foreignKey.references_table)}
              </option>
            ))
          )}
        </select>
      </div>
    )
  }

  return (
    <div className="form-field">
      <label>{fieldName}:</label>
      {typeof value === 'string' && value.length > 100 ? (
        <textarea
          value={value || ''}
          onChange={e => onChange(e.target.value)}
          rows={4}
        />
      ) : (
        <input
          type={fieldName.toLowerCase().includes('password') ? 'password' : 'text'}
          value={value || ''}
          onChange={e => onChange(e.target.value)}
        />
      )}
    </div>
  )
}
