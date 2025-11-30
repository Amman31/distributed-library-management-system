import { useState, useEffect } from 'react'
import { REGIONS, type TableData } from './types'
import { useDatabase } from './hooks/useDatabase'
import RegionSelection from './components/RegionSelection'
import Dashboard from './components/Dashboard'
import EditRecordModal from './components/EditRecordModal'
import CreateRecordModal from './components/CreateRecordModal'
import DeleteConfirmModal from './components/DeleteConfirmModal'

function App() {
  const [selectedRegion, setSelectedRegion] = useState<string | null>(null)
  const [editingRecord, setEditingRecord] = useState<TableData | null>(null)
  const [creatingRecord, setCreatingRecord] = useState<TableData | null>(null)
  const [deletingRecord, setDeletingRecord] = useState<TableData | null>(null)

  const {
    tables,
    selectedTable,
    setSelectedTable,
    tableData,
    loading,
    error,
    stats,
    foreignKeys,
    relatedData,
    loadForeignKeys,
    loadRelatedData,
    createRecord,
    updateRecord,
    deleteRecord,
  } = useDatabase(selectedRegion)

  useEffect(() => {
    const savedRegion = localStorage.getItem('selectedRegion')
    if (savedRegion && REGIONS.some(r => r.name === savedRegion)) {
      setSelectedRegion(savedRegion)
    }
  }, [])

  const handleRegionSelect = (region: string) => {
    setSelectedRegion(region)
    localStorage.setItem('selectedRegion', region)
    setSelectedTable(null)
  }

  const handleChangeRegion = () => {
    setSelectedRegion(null)
    localStorage.removeItem('selectedRegion')
    setSelectedTable(null)
  }

  const handleEdit = (record: TableData) => {
    setEditingRecord({ ...record })
  }

  const handleFieldChange = (field: string, value: any) => {
    if (editingRecord) {
      setEditingRecord({ ...editingRecord, [field]: value })
    }
    if (creatingRecord) {
      setCreatingRecord({ ...creatingRecord, [field]: value })
    }
  }

  const handleUpdate = async () => {
    if (!selectedRegion || !selectedTable || !editingRecord) return
    const result = await updateRecord(selectedTable, editingRecord)
    if (result && !result.error) {
      setEditingRecord(null)
    }
  }

  const handleStartCreate = (table: string) => {
    if (!selectedRegion) return

    const emptyRecord: TableData = {}
    if (tableData && tableData.length > 0) {
      Object.keys(tableData[0]).forEach(key => {
        const tableNameId = table.toLowerCase().slice(0, -1) + 'id'
        const isPrimaryKey = key.toLowerCase() === tableNameId && typeof tableData[0][key] === 'number'
        if (!isPrimaryKey) {
          emptyRecord[key] = ''
        }
      })
    } else {
      const tableStructures: Record<string, string[]> = {
        'Authors': ['FirstName', 'LastName', 'BirthYear', 'Nationality'],
        'Books': ['Title', 'AuthorID', 'Genre', 'PublishedYear', 'ISBN'],
        'Members': ['FirstName', 'LastName', 'JoinDate', 'Email'],
        'Loans': ['BookID', 'MemberID', 'LoanDate', 'ReturnDate', 'Status'],
        'Reviews': ['BookID', 'MemberID', 'Rating', 'Comment', 'ReviewDate'],
      }
      const fields = tableStructures[table] || []
      fields.forEach(field => {
        emptyRecord[field] = ''
      })
    }

    setCreatingRecord(emptyRecord)

    if (!foreignKeys[table]) {
      loadForeignKeys(selectedRegion, table)
    } else {
      foreignKeys[table].forEach((fk) => {
        if (!relatedData[fk.references_table]) {
          loadRelatedData(selectedRegion, fk.references_table)
        }
      })
    }
  }

  const handleCreate = async () => {
    if (!selectedRegion || !selectedTable || !creatingRecord) return
    const result = await createRecord(selectedTable, creatingRecord)
    if (result && !result.error) {
      setCreatingRecord(null)
    }
  }

  const handleDelete = (record: TableData) => {
    setDeletingRecord(record)
  }

  const handleConfirmDelete = async () => {
    if (!selectedRegion || !selectedTable || !deletingRecord) return
    const result = await deleteRecord(selectedTable, deletingRecord)
    if (result && !result.error) {
      setDeletingRecord(null)
    }
  }

  if (!selectedRegion) {
    return <RegionSelection onSelectRegion={handleRegionSelect} />
  }

  return (
    <>
      {error && <div className="error-message">{error}</div>}
      <Dashboard
        region={selectedRegion}
        tables={tables}
        selectedTable={selectedTable}
        tableData={tableData}
        stats={stats}
        loading={loading}
        onSelectTable={setSelectedTable}
        onAddNew={() => selectedTable && handleStartCreate(selectedTable)}
        onEdit={handleEdit}
        onDelete={handleDelete}
        onChangeRegion={handleChangeRegion}
      />

      {editingRecord && selectedTable && (
        <EditRecordModal
          record={editingRecord}
          table={selectedTable}
          region={selectedRegion}
          loading={loading}
          foreignKeys={foreignKeys}
          relatedData={relatedData}
          onFieldChange={handleFieldChange}
          onSave={handleUpdate}
          onCancel={() => setEditingRecord(null)}
        />
      )}

      {creatingRecord && selectedTable && (
        <CreateRecordModal
          record={creatingRecord}
          table={selectedTable}
          region={selectedRegion}
          loading={loading}
          foreignKeys={foreignKeys}
          relatedData={relatedData}
          onFieldChange={handleFieldChange}
          onSave={handleCreate}
          onCancel={() => setCreatingRecord(null)}
        />
      )}

      {deletingRecord && selectedTable && (
        <DeleteConfirmModal
          table={selectedTable}
          loading={loading}
          onConfirm={handleConfirmDelete}
          onCancel={() => setDeletingRecord(null)}
        />
      )}
    </>
  )
}

export default App
