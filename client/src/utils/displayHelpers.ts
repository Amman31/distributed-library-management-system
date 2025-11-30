import type { TableData } from '../types'

export const getDisplayLabel = (record: TableData, tableName: string): string => {
  if (tableName === 'Authors') {
    return `${record.FirstName || ''} ${record.LastName || ''}`.trim() || `Author ID: ${record.AuthorID}`
  }
  if (tableName === 'Books') {
    return `${record.Title || ''} (${record.ISBN || 'No ISBN'})`.trim() || `Book ID: ${record.BookID}`
  }
  if (tableName === 'Members') {
    return `${record.FirstName || ''} ${record.LastName || ''} (${record.Email || ''})`.trim() || `Member ID: ${record.MemberID}`
  }
  const idField = Object.keys(record).find(k => k.toLowerCase().endsWith('id'))
  return idField ? `${tableName} ID: ${record[idField]}` : JSON.stringify(record)
}
