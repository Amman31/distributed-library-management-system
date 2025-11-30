const API_BASE_URL = 'http://localhost:5000/api'

export const api = {
  async getRegions() {
    const response = await fetch(`${API_BASE_URL}/regions`)
    return response.json()
  },

  async getTables() {
    const response = await fetch(`${API_BASE_URL}/tables`)
    return response.json()
  },

  async getTableData(region: string, table: string) {
    const response = await fetch(`${API_BASE_URL}/data/${region}/${table}`)
    return response.json()
  },

  async getRecord(region: string, table: string, id: number) {
    const response = await fetch(`${API_BASE_URL}/data/${region}/${table}/${id}`)
    return response.json()
  },

  async createRecord(region: string, table: string, data: any) {
    const response = await fetch(`${API_BASE_URL}/data/${region}/${table}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    })
    return response.json()
  },

  async updateRecord(region: string, table: string, id: number, data: any) {
    const response = await fetch(`${API_BASE_URL}/data/${region}/${table}/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    })
    return response.json()
  },

  async deleteRecord(region: string, table: string, id: number) {
    const response = await fetch(`${API_BASE_URL}/data/${region}/${table}/${id}`, {
      method: 'DELETE',
    })
    return response.json()
  },

  async getStats(region: string) {
    const response = await fetch(`${API_BASE_URL}/stats/${region}`)
    return response.json()
  },

  async getForeignKeys(region: string, table: string) {
    const response = await fetch(`${API_BASE_URL}/foreign-keys/${region}/${table}`)
    return response.json()
  },

  async getRelatedData(region: string, table: string) {
    const response = await fetch(`${API_BASE_URL}/related-data/${region}/${table}`)
    return response.json()
  },
}

