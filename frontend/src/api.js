const API_BASE = '/api/v1'

async function fetchAPI(endpoint, options = {}) {
  const url = `${API_BASE}${endpoint}`
  
  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  }
  
  const response = await fetch(url, config)
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.detail || `API error: ${response.status}`)
  }
  
  return response.json()
}

// Dashboard & Analytics
export const getDashboardStats = (days = 30) => 
  fetchAPI(`/analytics/dashboard?days=${days}`)

export const getRiskDistribution = () => 
  fetchAPI('/analytics/risk-distribution')

export const getFraudTrends = (days = 30) => 
  fetchAPI(`/analytics/trends?days=${days}`)

export const getTopRisks = (limit = 10) => 
  fetchAPI(`/analytics/top-risks?limit=${limit}`)

// Transactions
export const getTransactions = (params = {}) => {
  const query = new URLSearchParams(params).toString()
  return fetchAPI(`/transactions?${query}`)
}

export const getTransaction = (id) => 
  fetchAPI(`/transactions/${id}`)

export const getTransactionStats = () => 
  fetchAPI('/transactions/stats')

export const analyzeTransaction = (id) => 
  fetchAPI(`/transactions/${id}/analyze`)

// Fraud Alerts
export const getAlerts = (params = {}) => {
  const query = new URLSearchParams(params).toString()
  return fetchAPI(`/alerts?${query}`)
}

export const getAlertsSummary = () => 
  fetchAPI('/alerts/summary')

export const getAlert = (id) => 
  fetchAPI(`/alerts/${id}`)

export const updateAlert = (id, data) => 
  fetchAPI(`/alerts/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  })

export const aiAnalyzeAlert = (id) => 
  fetchAPI(`/alerts/${id}/ai-analyze`, { method: 'POST' })

export const resolveAlert = (id, isFraud, notes = '') => 
  fetchAPI(`/alerts/${id}/resolve?is_fraud=${isFraud}&resolution_notes=${encodeURIComponent(notes)}`, {
    method: 'POST',
  })

// Clients
export const getClients = (params = {}) => {
  const query = new URLSearchParams(params).toString()
  return fetchAPI(`/clients?${query}`)
}

export const getClient = (id) => 
  fetchAPI(`/clients/${id}`)

export const getClientRiskProfile = (id) => 
  fetchAPI(`/clients/${id}/risk-profile`)

export const analyzeClient = (id) => 
  fetchAPI(`/clients/${id}/analyze`)

export const getClientTransactions = (id, params = {}) => {
  const query = new URLSearchParams(params).toString()
  return fetchAPI(`/clients/${id}/transactions?${query}`)
}

// Chat
export const sendChatMessage = (message, sessionId = null, contextType = null, contextId = null) => 
  fetchAPI('/chat', {
    method: 'POST',
    body: JSON.stringify({
      message,
      session_id: sessionId,
      context_type: contextType,
      context_id: contextId,
    }),
  })

export const getChatSessions = () => 
  fetchAPI('/chat/sessions')

export const getChatSession = (sessionId) => 
  fetchAPI(`/chat/sessions/${sessionId}`)

// Search
export const searchTransactions = (query, filters = {}) => {
  const params = new URLSearchParams({ q: query, ...filters }).toString()
  return fetchAPI(`/search/transactions?${params}`)
}

export const searchAlerts = (query, filters = {}) => {
  const params = new URLSearchParams({ q: query, ...filters }).toString()
  return fetchAPI(`/search/alerts?${params}`)
}

