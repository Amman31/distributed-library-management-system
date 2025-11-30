import type { TableData } from '../types'
import './TableViewer.css'

interface TableViewerProps {
  table: string
  tableData: TableData[]
  loading: boolean
  onAddNew: () => void
  onEdit: (record: TableData) => void
  onDelete: (record: TableData) => void
}

export default function TableViewer({ table, tableData, loading, onAddNew, onEdit, onDelete }: TableViewerProps) {
  if (loading) {
    return (
      <div className="table-viewer">
        <h2>{table}</h2>
        <div className="loading">Loading...</div>
      </div>
    )
  }

  return (
    <div className="table-viewer">
      <h2>{table}</h2>
      <div className="table-controls">
        <button className="add-btn" onClick={onAddNew}>
          Add Data
        </button>
      </div>
      {tableData.length === 0 ? (
        <div className="no-data">
          <p>No data</p>
          <button className="add-btn" onClick={onAddNew} style={{ marginTop: '20px' }}>
            Add Data
          </button>
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                {Object.keys(tableData[0]).map(key => (
                  <th key={key}>{key}</th>
                ))}
                <th></th>
              </tr>
            </thead>
            <tbody>
              {tableData.map((row, index) => (
                <tr key={index}>
                  {Object.entries(row).map(([key, value]) => (
                    <td key={key}>
                      {key.toLowerCase().includes('image') && typeof value === 'object'
                        ? '[Binary Data]'
                        : String(value || '')}
                    </td>
                  ))}
                  <td>
                    <div className="action-buttons">
                      <button className="edit-btn" onClick={() => onEdit(row)}>
                        Edit
                      </button>
                      <button className="delete-btn" onClick={() => onDelete(row)}>
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

