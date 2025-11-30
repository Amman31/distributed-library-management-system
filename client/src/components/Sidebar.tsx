import './Sidebar.css'

interface SidebarProps {
  tables: string[]
  selectedTable: string | null
  stats: Record<string, number>
  onSelectTable: (table: string) => void
}

export default function Sidebar({ tables, selectedTable, stats, onSelectTable }: SidebarProps) {
  return (
    <div className="sidebar">
      <h2>Database Tables</h2>
      <div className="stats-summary">
        {Object.entries(stats).map(([table, count]) => (
          <div key={table} className="stat-item">
            <span className="stat-table">{table}:</span>
            <span className="stat-count">{count}</span>
          </div>
        ))}
      </div>
      <div className="table-list">
        {tables.map(table => (
          <button
            key={table}
            className={`table-button ${selectedTable === table ? 'active' : ''}`}
            onClick={() => onSelectTable(table)}
          >
            {table}
          </button>
        ))}
      </div>
    </div>
  )
}

