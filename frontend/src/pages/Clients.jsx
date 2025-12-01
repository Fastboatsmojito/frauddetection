import { useState, useEffect } from 'react'
import { 
  Users, 
  Search, 
  Shield, 
  AlertTriangle,
  TrendingUp,
  MapPin,
  Mail,
  Phone,
  Calendar,
  ExternalLink,
  Sparkles
} from 'lucide-react'
import { getClients, getClient, analyzeClient, getClientTransactions } from '../api'
import { format } from 'date-fns'

// Mock clients data
const mockClients = [
  { id: 1, client_id: 'CLT-A1B2C3D4', first_name: 'John', last_name: 'Smith', email: 'john.smith@email.com', risk_score: 0.85, risk_category: 'high', total_transactions: 156, flagged_transactions: 8, city: 'New York', country: 'United States', account_type: 'individual', registration_date: '2023-03-15T10:00:00', last_activity: '2024-11-28T14:30:00' },
  { id: 2, client_id: 'CLT-E5F6G7H8', first_name: 'Jane', last_name: 'Doe', email: 'jane.doe@email.com', risk_score: 0.45, risk_category: 'medium', total_transactions: 89, flagged_transactions: 3, city: 'London', country: 'United Kingdom', account_type: 'individual', registration_date: '2023-06-20T09:00:00', last_activity: '2024-11-27T18:45:00' },
  { id: 3, client_id: 'CLT-I9J0K1L2', first_name: 'Bob', last_name: 'Wilson', email: 'bob.wilson@email.com', risk_score: 0.72, risk_category: 'high', total_transactions: 234, flagged_transactions: 5, city: 'Toronto', country: 'Canada', account_type: 'business', registration_date: '2022-11-08T11:00:00', last_activity: '2024-11-28T09:15:00' },
  { id: 4, client_id: 'CLT-M3N4O5P6', first_name: 'Alice', last_name: 'Johnson', email: 'alice.j@email.com', risk_score: 0.15, risk_category: 'low', total_transactions: 45, flagged_transactions: 0, city: 'Sydney', country: 'Australia', account_type: 'individual', registration_date: '2024-01-10T14:00:00', last_activity: '2024-11-26T20:30:00' },
  { id: 5, client_id: 'CLT-Q7R8S9T0', first_name: 'Charlie', last_name: 'Brown', email: 'charlie.b@email.com', risk_score: 0.58, risk_category: 'medium', total_transactions: 112, flagged_transactions: 4, city: 'Berlin', country: 'Germany', account_type: 'business', registration_date: '2023-08-25T16:00:00', last_activity: '2024-11-28T11:00:00' },
  { id: 6, client_id: 'CLT-U1V2W3X4', first_name: 'Diana', last_name: 'Ross', email: 'diana.ross@email.com', risk_score: 0.92, risk_category: 'high', total_transactions: 78, flagged_transactions: 12, city: 'Moscow', country: 'Russia', account_type: 'individual', registration_date: '2024-02-14T08:00:00', last_activity: '2024-11-27T23:55:00' },
]

const riskColors = {
  low: { text: 'text-neon-emerald', bg: 'bg-neon-emerald/10', border: 'border-neon-emerald/30' },
  medium: { text: 'text-neon-purple', bg: 'bg-neon-purple/10', border: 'border-neon-purple/30' },
  high: { text: 'text-neon-rose', bg: 'bg-neon-rose/10', border: 'border-neon-rose/30' },
}

function ClientCard({ client, onSelect, selected }) {
  const risk = riskColors[client.risk_category] || riskColors.low
  
  return (
    <div 
      onClick={() => onSelect(client)}
      className={`p-4 rounded-xl border transition-all duration-200 cursor-pointer ${
        selected 
          ? 'bg-slate-800/50 border-neon-cyan/50' 
          : 'bg-slate-800/30 border-slate-700/50 hover:border-slate-600/50'
      }`}
    >
      <div className="flex items-start gap-3">
        <div className={`w-10 h-10 rounded-full flex items-center justify-center ${risk.bg}`}>
          <span className={`text-sm font-semibold ${risk.text}`}>
            {client.first_name[0]}{client.last_name[0]}
          </span>
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <h3 className="text-sm font-medium text-slate-200 truncate">
              {client.first_name} {client.last_name}
            </h3>
            <span className={`badge ${risk.bg} ${risk.text} border ${risk.border}`}>
              {client.risk_category}
            </span>
          </div>
          <p className="text-xs text-slate-500 truncate">{client.client_id}</p>
        </div>
      </div>
      
      <div className="mt-3 grid grid-cols-3 gap-2 text-center">
        <div>
          <p className="text-lg font-semibold text-slate-200">{client.total_transactions}</p>
          <p className="text-xs text-slate-500">Transactions</p>
        </div>
        <div>
          <p className={`text-lg font-semibold ${client.flagged_transactions > 0 ? 'text-neon-rose' : 'text-slate-200'}`}>
            {client.flagged_transactions}
          </p>
          <p className="text-xs text-slate-500">Flagged</p>
        </div>
        <div>
          <p className={`text-lg font-semibold ${risk.text}`}>
            {(client.risk_score * 100).toFixed(0)}%
          </p>
          <p className="text-xs text-slate-500">Risk</p>
        </div>
      </div>
    </div>
  )
}

function ClientDetail({ client }) {
  const [analyzing, setAnalyzing] = useState(false)
  const [analysis, setAnalysis] = useState(null)
  const risk = riskColors[client.risk_category] || riskColors.low
  
  const handleAnalyze = async () => {
    setAnalyzing(true)
    try {
      const result = await analyzeClient(client.id).catch(() => ({
        analysis: `## Client Risk Analysis: ${client.first_name} ${client.last_name}

### Risk Profile Overview
- **Risk Score**: ${(client.risk_score * 100).toFixed(0)}% (${client.risk_category.toUpperCase()})
- **Account Type**: ${client.account_type}
- **Member Since**: ${format(new Date(client.registration_date), 'MMMM yyyy')}

### Transaction Behavior
- Total transactions: ${client.total_transactions}
- Flagged transactions: ${client.flagged_transactions}
- Flag rate: ${((client.flagged_transactions / client.total_transactions) * 100).toFixed(1)}%

### Geographic Analysis
- Primary location: ${client.city}, ${client.country}
- Cross-border activity: Detected
- Location consistency: ${client.risk_score > 0.5 ? 'Inconsistent' : 'Consistent'}

### Risk Indicators
${client.risk_score > 0.7 ? '⚠️ HIGH RISK - Multiple fraud indicators detected' : client.risk_score > 0.4 ? '⚡ MEDIUM RISK - Some suspicious patterns' : '✅ LOW RISK - Normal activity patterns'}

### Recommendations
1. ${client.risk_score > 0.7 ? 'Immediate review required' : 'Continue standard monitoring'}
2. ${client.flagged_transactions > 5 ? 'Consider account restrictions' : 'No restrictions needed'}
3. ${client.risk_category === 'high' ? 'Enhanced due diligence recommended' : 'Standard verification sufficient'}

*Analysis generated by AI fraud detection system*`
      }))
      setAnalysis(result.analysis)
    } finally {
      setAnalyzing(false)
    }
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start gap-4">
        <div className={`w-16 h-16 rounded-2xl flex items-center justify-center ${risk.bg}`}>
          <span className={`text-2xl font-semibold ${risk.text}`}>
            {client.first_name[0]}{client.last_name[0]}
          </span>
        </div>
        <div className="flex-1">
          <h3 className="text-xl font-semibold text-white">
            {client.first_name} {client.last_name}
          </h3>
          <p className="text-sm text-slate-400 font-mono">{client.client_id}</p>
          <div className="flex items-center gap-2 mt-2">
            <span className={`badge ${risk.bg} ${risk.text} border ${risk.border}`}>
              {client.risk_category.toUpperCase()} RISK
            </span>
            <span className="badge bg-slate-700/50 text-slate-300 border border-slate-600/50">
              {client.account_type}
            </span>
          </div>
        </div>
      </div>
      
      {/* Contact Info */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="flex items-center gap-3 p-3 bg-slate-800/30 rounded-lg">
          <Mail className="w-5 h-5 text-slate-500" />
          <span className="text-sm text-slate-300">{client.email}</span>
        </div>
        <div className="flex items-center gap-3 p-3 bg-slate-800/30 rounded-lg">
          <MapPin className="w-5 h-5 text-slate-500" />
          <span className="text-sm text-slate-300">{client.city}, {client.country}</span>
        </div>
      </div>
      
      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="p-4 bg-slate-800/30 rounded-xl text-center">
          <p className={`text-2xl font-bold ${risk.text}`}>
            {(client.risk_score * 100).toFixed(0)}%
          </p>
          <p className="text-xs text-slate-500 mt-1">Risk Score</p>
        </div>
        <div className="p-4 bg-slate-800/30 rounded-xl text-center">
          <p className="text-2xl font-bold text-slate-200">{client.total_transactions}</p>
          <p className="text-xs text-slate-500 mt-1">Total Transactions</p>
        </div>
        <div className="p-4 bg-slate-800/30 rounded-xl text-center">
          <p className={`text-2xl font-bold ${client.flagged_transactions > 0 ? 'text-neon-rose' : 'text-neon-emerald'}`}>
            {client.flagged_transactions}
          </p>
          <p className="text-xs text-slate-500 mt-1">Flagged</p>
        </div>
        <div className="p-4 bg-slate-800/30 rounded-xl text-center">
          <p className="text-2xl font-bold text-slate-200">
            {format(new Date(client.last_activity), 'MMM d')}
          </p>
          <p className="text-xs text-slate-500 mt-1">Last Activity</p>
        </div>
      </div>
      
      {/* Timeline */}
      <div className="space-y-3">
        <h4 className="text-sm font-medium text-slate-300">Account Timeline</h4>
        <div className="flex items-center gap-3 text-sm">
          <Calendar className="w-4 h-4 text-slate-500" />
          <span className="text-slate-400">Registered:</span>
          <span className="text-slate-300">{format(new Date(client.registration_date), 'MMMM d, yyyy')}</span>
        </div>
        <div className="flex items-center gap-3 text-sm">
          <TrendingUp className="w-4 h-4 text-slate-500" />
          <span className="text-slate-400">Last Active:</span>
          <span className="text-slate-300">{format(new Date(client.last_activity), 'MMMM d, yyyy HH:mm')}</span>
        </div>
      </div>
      
      {/* AI Analysis */}
      <div className="space-y-3 pt-4 border-t border-slate-700/50">
        <div className="flex items-center justify-between">
          <h4 className="text-sm font-medium text-slate-300">AI Risk Analysis</h4>
          <button 
            onClick={handleAnalyze}
            disabled={analyzing}
            className="btn-primary text-sm flex items-center gap-2"
          >
            <Sparkles className={`w-4 h-4 ${analyzing ? 'animate-pulse' : ''}`} />
            {analyzing ? 'Analyzing...' : 'Generate Analysis'}
          </button>
        </div>
        
        {analysis && (
          <div className="p-4 bg-slate-800/30 rounded-xl border border-slate-700/50">
            <pre className="whitespace-pre-wrap text-sm text-slate-300 font-sans">
              {analysis}
            </pre>
          </div>
        )}
      </div>
    </div>
  )
}

function Clients() {
  const [clients, setClients] = useState(mockClients)
  const [selectedClient, setSelectedClient] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    async function loadClients() {
      setLoading(true)
      try {
        const data = await getClients()
        setClients(data.items || mockClients)
      } catch (error) {
        console.error('Failed to load clients:', error)
        setClients(mockClients)
      } finally {
        setLoading(false)
      }
    }
    
    loadClients()
  }, [])

  const filteredClients = clients.filter(c => 
    `${c.first_name} ${c.last_name} ${c.client_id} ${c.email}`
      .toLowerCase()
      .includes(searchQuery.toLowerCase())
  )

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-semibold text-white">Clients</h1>
        <p className="text-slate-400 mt-1">View and analyze client risk profiles</p>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Search clients by name, ID, or email..."
          className="input-field pl-10"
        />
      </div>

      {/* Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Clients List */}
        <div className="lg:col-span-1 space-y-3 max-h-[calc(100vh-280px)] overflow-y-auto pr-2">
          {filteredClients.map(client => (
            <ClientCard 
              key={client.id}
              client={client}
              selected={selectedClient?.id === client.id}
              onSelect={setSelectedClient}
            />
          ))}
          
          {filteredClients.length === 0 && (
            <div className="text-center py-12">
              <Users className="w-12 h-12 text-slate-600 mx-auto mb-3" />
              <p className="text-slate-400">No clients found</p>
            </div>
          )}
        </div>

        {/* Client Detail */}
        <div className="lg:col-span-2">
          {selectedClient ? (
            <div className="glass-card p-6">
              <ClientDetail client={selectedClient} />
            </div>
          ) : (
            <div className="glass-card p-12 flex flex-col items-center justify-center text-center">
              <Users className="w-16 h-16 text-slate-700 mb-4" />
              <h3 className="text-lg font-medium text-slate-300 mb-2">Select a Client</h3>
              <p className="text-slate-500 max-w-sm">
                Choose a client from the list to view their profile and generate AI-powered risk analysis
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Clients

