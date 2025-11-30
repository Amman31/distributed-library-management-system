export interface Region {
  name: string
  displayName: string
}

export interface TableData {
  [key: string]: any
}

export interface ForeignKey {
  column: string
  references_table: string
  references_column: string
}

export const REGIONS: Region[] = [
  { name: 'europe', displayName: 'European Database' },
  { name: 'asia', displayName: 'Asian Database' },
  { name: 'africa', displayName: 'African Database' },
]

