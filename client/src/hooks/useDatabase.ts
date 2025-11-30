import { useState, useEffect, useCallback } from 'react'
import type { TableData, ForeignKey } from '../types'
import { api } from '../utils/api'

export function useDatabase(region: string | null) {
  const [tables, setTables] = useState<string[]>([])
  const [selectedTable, setSelectedTable] = useState<string | null>(null)
  const [tableData, setTableData] = useState<TableData[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [stats, setStats] = useState<Record<string, number>>({})
  const [foreignKeys, setForeignKeys] = useState<Record<string, ForeignKey[]>>({})
  const [relatedData, setRelatedData] = useState<Record<string, TableData[]>>({})

  const loadTables = useCallback(async () => {
    const data = await api.getTables()
    setTables(data.tables || [])
  }, [])

  const loadStats = useCallback(async (reg: string) => {
    const data = await api.getStats(reg)
    setStats(data.stats || {})
  }, [])

  const loadTableData = useCallback(async (reg: string, table: string) => {
    setLoading(true)
    setError(null)
    const data = await api.getTableData(reg, table)
    if (data.error) {
      setError(data.error)
    } else {
      setTableData(data.data || [])
    }
    setLoading(false)
  }, [])

  const loadForeignKeys = useCallback(async (reg: string, table: string) => {
    const data = await api.getForeignKeys(reg, table)
    if (data.foreign_keys) {
      setForeignKeys(prev => ({ ...prev, [table]: data.foreign_keys }))
      data.foreign_keys.forEach((fk: ForeignKey) => {
        loadRelatedData(reg, fk.references_table)
      })
    }
  }, [])

  const loadRelatedData = useCallback(async (reg: string, table: string) => {
    const data = await api.getRelatedData(reg, table)
    if (data.data) {
      setRelatedData(prev => ({ ...prev, [table]: data.data }))
    }
  }, [])

  const createRecord = useCallback(async (table: string, record: TableData) => {
    if (!region) return
    setLoading(true)
    setError(null)
    const data = await api.createRecord(region, table, record)
    if (data.error) {
      setError(data.error)
    } else {
      await loadTableData(region, table)
      await loadStats(region)
      if (['Authors', 'Books', 'Members'].includes(table)) {
        await loadRelatedData(region, table)
      }
      return data
    }
    setLoading(false)
  }, [region, loadTableData, loadStats, loadRelatedData])

  const updateRecord = useCallback(async (table: string, record: TableData) => {
    if (!region) return
    const pkField = Object.keys(record).find(
      key => key.toLowerCase().endsWith('id') && typeof record[key] === 'number'
    )
    if (!pkField) {
      setError('Could not find primary key')
      return
    }
    setLoading(true)
    setError(null)
    const data = await api.updateRecord(region, table, record[pkField] as number, record)
    if (data.error) {
      setError(data.error)
    } else {
      await loadTableData(region, table)
      await loadStats(region)
      return data
    }
    setLoading(false)
  }, [region, loadTableData, loadStats])

  const deleteRecord = useCallback(async (table: string, record: TableData) => {
    if (!region) return
    const pkField = Object.keys(record).find(
      key => key.toLowerCase().endsWith('id') && typeof record[key] === 'number'
    )
    if (!pkField) {
      setError('Could not find primary key')
      return
    }
    setLoading(true)
    setError(null)
    const data = await api.deleteRecord(region, table, record[pkField] as number)
    if (data.error) {
      setError(data.error)
    } else {
      await loadTableData(region, table)
      await loadStats(region)
      if (['Authors', 'Books', 'Members'].includes(table)) {
        await loadRelatedData(region, table)
      }
      return data
    }
    setLoading(false)
  }, [region, loadTableData, loadStats, loadRelatedData])

  useEffect(() => {
    if (region) {
      loadTables()
      loadStats(region)
    }
  }, [region, loadTables, loadStats])

  useEffect(() => {
    if (region && selectedTable) {
      loadTableData(region, selectedTable)
      loadForeignKeys(region, selectedTable)
    }
  }, [region, selectedTable, loadTableData, loadForeignKeys])

  useEffect(() => {
    if (region && selectedTable && foreignKeys[selectedTable]) {
      foreignKeys[selectedTable].forEach((fk: ForeignKey) => {
        if (!relatedData[fk.references_table]) {
          loadRelatedData(region, fk.references_table)
        }
      })
    }
  }, [region, selectedTable, foreignKeys, relatedData, loadRelatedData])

  return {
    tables,
    selectedTable,
    setSelectedTable,
    tableData,
    loading,
    error,
    setError,
    stats,
    foreignKeys,
    relatedData,
    loadTableData,
    loadForeignKeys,
    loadRelatedData,
    createRecord,
    updateRecord,
    deleteRecord,
  }
}
