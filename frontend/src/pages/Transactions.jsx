import { useState, useEffect } from 'react'
import { 
  Search, 
  Filter, 
  ArrowUpDown,
  AlertTriangle,
  CheckCircle,
  ExternalLink,
  RefreshCw
} from 'lucide-react'
import { getTransactions, getTransactionStats } from '../api'
import { format } from 'date-fns'

// Mock data
const mockTransactions = [
  { id: 1, transaction_id: 'TX-20241128-A1B2C3D4', type: 'payment', amount: 5420.00, currency: 'USD', risk_score: 0.12, is_flagged: false, transaction_date: '2024-11-28T14:32:00', location_country: 'United States', merchant_name: 'Amazon' },
  { id: 2, transaction_id: 'TX-20241128-E5F6G7H8', type: 'wire_transfer', amount: 25000.00, currency: 'USD', risk_score: 0.78, is_flagged: true, transaction_date: '2024-11-28T12:15:00', location_country: 'Nigeria', merchant_name: 'Wire Transfer' },
  { id: 3, transaction_id: 'TX-20241127-I9J0K1L2', type: 'card_payment', amount: 189.99, currency: 'EUR', risk_score: 0.05, is_flagged: false, transaction_date: '2024-11-27T18:45:00', location_country: 'Germany', merchant_name: 'Best Buy' },
  { id: 4, transaction_id: 'TX-20241127-M3N4O5P6', type: 'payment', amount: 12500.00, currency: 'USD', risk_score: 0.92, is_flagged: true, transaction_date: '2024-11-27T03:22:00', location_country: 'Russia', merchant_name: 'Crypto Exchange' },
  { id: 5, transaction_id: 'TX-20241126-Q7R8S9T0', type: 'stock_trade', amount: 8750.00, currency: 'USD', risk_score: 0.35, is_flagged: false, transaction_date: '2024-11-26T09:30:00', location_country: 'United States', merchant_name: 'E*Trade' },
  { id: 6, transaction_id: 'TX-20241126-U1V2W3X4', type: 'claim', amount: 3200.00, currency: 'USD', risk_score: 0.45, is_flagged: false, transaction_date: '2024-11-26T11:20:00', location_country: 'Canada', merchant_name: 'Insurance Claim' },
  { id: 7, transaction_id: 'TX-20241125-Y5Z6A7B8', type: 'wire_transfer', amount: 50000.00, currency: 'USD', risk_score: 0.88, is_flagged: true, transaction_date: '2024-11-25T23:55:00', location_country: 'China', merchant_name: 'International Wire' },
  { id: 8, transaction_id: 'TX-20241125-C9D0E1F2', type: 'payment', amount: 299.00, currency: 'GBP', risk_score: 0.08, is_flagged: false, transaction_date: '2024-11-25T16:40:00', location_country: 'United Kingdom', merchant_name: 'Apple Store' },
]

const typeColors = {
  payment: 'bg-blue-500/10 text-blue-400 border-blue-500/30',
  wire_transfer: 'bg-purple-500/10 text-purple-400 border-purple-500/30',
  card_payment: 'bg-green-500/10 text-green-400 border-green-500/30',
  stock_trade: 'bg-amber-500/10 text-amber-400 border-amber-500/30',
  claim: 'bg-rose-500/10 text-rose-400 border-rose-500/30',
}

function RiskIndicator({ score }) {
  const getColor = () => {
    if (score >= 0.8) return 'bg-neon-rose'
    if (score >= 0.5) return 'bg-neon-amber'
    if (score >= 0.3) return 'bg-neon-purple'
    return 'bg-neon-emerald'
  }
  
  return (
    <div className="flex items-center gap-2">
      <div className="w-20 h-2 bg-slate-700/50 rounded-full overflow-hidden">
        <div 
          className={`h-full ${getColor()} rounded-full transition-all duration-500`}
          style={{ width: `${score * 100}%` }}
        />
      </div>
      <span className="text-xs text-slate-400 w-10">{(score * 100).toFixed(0)}%</span>
    </div>
  )
}

function Transactions() {
  const [transactions, setTransactions] = useState(mockTransactions)
  const [loading, setLoading] = useState(false)
  const [page, setPage] = useState(1)
  const [filters, setFilters] = useState({
    type: '',
    flagged: '',
    minAmount: '',
    maxAmount: '',
  })
  const [showFilters, setShowFilters] = useState(false)

  useEffect(() => {
    async function loadTransactions() {
      setLoading(true)
      try {
        const params = { page, page_size: 20 }
        if (filters.type) params.type = filters.type
        if (filters.flagged) params.flagged = filters.flagged === 'true'
        if (filters.minAmount) params.min_amount = filters.minAmount
        if (filters.maxAmount) params.max_amount = filters.maxAmount
        
        const data = await getTransactions(params)
        setTransactions(data.items || mockTransactions)
      } catch (error) {
        console.error('Failed to load transactions:', error)
        setTransactions(mockTransactions)
      } finally {
        setLoading(false)
      }
    }
    
    loadTransactions()
  }, [page, filters])

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-white">Transactions</h1>
          <p className="text-slate-400 mt-1">Monitor and analyze transaction data</p>
        </div>
        <button 
          onClick={() => setLoading(true)}
          className="btn-secondary flex items-center gap-2"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {/* Search and Filters */}
      <div className="glass-card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" />
            <input
              type="text"
              placeholder="Search by transaction ID, merchant, location..."
              className="input-field pl-10"
            />
          </div>
          <button 
            onClick={() => setShowFilters(!showFilters)}
            className={`btn-secondary flex items-center gap-2 ${showFilters ? 'bg-slate-700/50' : ''}`}
          >
            <Filter className="w-4 h-4" />
            Filters
          </button>
        </div>
        
        {showFilters && (
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 mt-4 pt-4 border-t border-slate-700/50">
            <select
              value={filters.type}
              onChange={(e) => setFilters({ ...filters, type: e.target.value })}
              className="input-field"
            >
              <option value="">All Types</option>
              <option value="payment">Payment</option>
              <option value="wire_transfer">Wire Transfer</option>
              <option value="card_payment">Card Payment</option>
              <option value="stock_trade">Stock Trade</option>
              <option value="claim">Claim</option>
            </select>
            
            <select
              value={filters.flagged}
              onChange={(e) => setFilters({ ...filters, flagged: e.target.value })}
              className="input-field"
            >
              <option value="">All Status</option>
              <option value="true">Flagged Only</option>
              <option value="false">Not Flagged</option>
            </select>
            
            <input
              type="number"
              placeholder="Min Amount"
              value={filters.minAmount}
              onChange={(e) => setFilters({ ...filters, minAmount: e.target.value })}
              className="input-field"
            />
            
            <input
              type="number"
              placeholder="Max Amount"
              value={filters.maxAmount}
              onChange={(e) => setFilters({ ...filters, maxAmount: e.target.value })}
              className="input-field"
            />
          </div>
        )}
      </div>

      {/* Table */}
      <div className="glass-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-slate-700/50">
                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                  Transaction
                </th>
                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                  <button className="flex items-center gap-1 hover:text-slate-200">
                    Type
                    <ArrowUpDown className="w-3 h-3" />
                  </button>
                </th>
                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                  <button className="flex items-center gap-1 hover:text-slate-200">
                    Amount
                    <ArrowUpDown className="w-3 h-3" />
                  </button>
                </th>
                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                  Location
                </th>
                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                  Risk Score
                </th>
                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                  Date
                </th>
                <th className="px-6 py-4"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/30">
              {transactions.map((tx) => (
                <tr key={tx.id} className="table-row">
                  <td className="px-6 py-4">
                    <div>
                      <p className="text-sm font-mono text-slate-200">{tx.transaction_id}</p>
                      <p className="text-xs text-slate-500">{tx.merchant_name}</p>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`badge border ${typeColors[tx.type] || typeColors.payment}`}>
                      {tx.type.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span className="text-sm font-medium text-slate-200">
                      {tx.currency} {tx.amount.toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span className="text-sm text-slate-400">{tx.location_country}</span>
                  </td>
                  <td className="px-6 py-4">
                    <RiskIndicator score={tx.risk_score} />
                  </td>
                  <td className="px-6 py-4">
                    {tx.is_flagged ? (
                      <span className="inline-flex items-center gap-1 badge risk-high">
                        <AlertTriangle className="w-3 h-3" />
                        Flagged
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 badge risk-low">
                        <CheckCircle className="w-3 h-3" />
                        Clear
                      </span>
                    )}
                  </td>
                  <td className="px-6 py-4">
                    <span className="text-sm text-slate-400">
                      {format(new Date(tx.transaction_date), 'MMM d, HH:mm')}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <button className="p-2 text-slate-400 hover:text-neon-cyan transition-colors">
                      <ExternalLink className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        
        {/* Pagination */}
        <div className="px-6 py-4 border-t border-slate-700/50 flex items-center justify-between">
          <p className="text-sm text-slate-400">
            Showing {transactions.length} transactions
          </p>
          <div className="flex gap-2">
            <button 
              onClick={() => setPage(Math.max(1, page - 1))}
              className="btn-secondary text-sm"
              disabled={page === 1}
            >
              Previous
            </button>
            <button 
              onClick={() => setPage(page + 1)}
              className="btn-secondary text-sm"
            >
              Next
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Transactions

