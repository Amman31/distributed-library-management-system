import { REGIONS, type TableData } from '../types'
import Sidebar from './Sidebar'
import TableViewer from './TableViewer'
import './Dashboard.css'

interface DashboardProps {
  region: string
  tables: string[]
  selectedTable: string | null
  tableData: TableData[]
  stats: Record<string, number>
  loading: boolean
  onSelectTable: (table: string) => void
  onAddNew: () => void
  onEdit: (record: TableData) => void
  onDelete: (record: TableData) => void
  onChangeRegion: () => void
}

export default function Dashboard({
  region,
  tables,
  selectedTable,
  tableData,
  stats,
  loading,
  onSelectTable,
  onAddNew,
  onEdit,
  onDelete,
  onChangeRegion,
}: DashboardProps) {
  return (
    <div className="app-container">
      <header className="app-header">
        <h4>Library Management System - {REGIONS.find(r => r.name === region)?.displayName}</h4>
        <button className="change-region-btn" onClick={onChangeRegion}>
          Change Database
        </button>
      </header>

      <div className="dashboard">
        <div className="main-content">
          {selectedTable ? (
            <TableViewer
              table={selectedTable}
              tableData={tableData}
              loading={loading}
              onAddNew={onAddNew}
              onEdit={onEdit}
              onDelete={onDelete}
            />
          ) : (
            <div className="welcome-message">
              <h2>Select a table to continue</h2>
            </div>
          )}
        </div>
        <Sidebar
          tables={tables}
          selectedTable={selectedTable}
          stats={stats}
          onSelectTable={onSelectTable}
        />
      </div>
    </div>
  )
}

