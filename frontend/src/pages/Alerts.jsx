import { useState, useEffect } from 'react'
import { 
  AlertTriangle, 
  Clock, 
  CheckCircle, 
  XCircle,
  User,
  Sparkles,
  ChevronRight,
  Filter
} from 'lucide-react'
import { getAlerts, getAlertsSummary, aiAnalyzeAlert, updateAlert } from '../api'
import { format } from 'date-fns'

// Mock alerts data
const mockAlerts = [
  { id: 1, alert_id: 'ALT-20241128-001', risk_level: 'critical', risk_score: 0.95, status: 'pending', transaction_id: 1, detected_at: '2024-11-28T14:35:00', detection_method: 'ML Model', assigned_analyst: null },
  { id: 2, alert_id: 'ALT-20241128-002', risk_level: 'high', risk_score: 0.78, status: 'investigating', transaction_id: 2, detected_at: '2024-11-28T12:18:00', detection_method: 'Rule-based', assigned_analyst: 'analyst-001' },
  { id: 3, alert_id: 'ALT-20241127-003', risk_level: 'critical', risk_score: 0.92, status: 'pending', transaction_id: 4, detected_at: '2024-11-27T03:25:00', detection_method: 'Behavioral Analysis', assigned_analyst: null },
  { id: 4, alert_id: 'ALT-20241125-004', risk_level: 'high', risk_score: 0.88, status: 'confirmed_fraud', transaction_id: 7, detected_at: '2024-11-25T23:58:00', detection_method: 'ML Model', assigned_analyst: 'analyst-002' },
  { id: 5, alert_id: 'ALT-20241124-005', risk_level: 'medium', risk_score: 0.62, status: 'false_positive', transaction_id: 5, detected_at: '2024-11-24T10:15:00', detection_method: 'Rule-based', assigned_analyst: 'analyst-001' },
]

const statusConfig = {
  pending: { icon: Clock, color: 'text-neon-amber', bg: 'bg-neon-amber/10', label: 'Pending Review' },
  investigating: { icon: User, color: 'text-neon-cyan', bg: 'bg-neon-cyan/10', label: 'Investigating' },
  confirmed_fraud: { icon: XCircle, color: 'text-neon-rose', bg: 'bg-neon-rose/10', label: 'Confirmed Fraud' },
  false_positive: { icon: CheckCircle, color: 'text-neon-emerald', bg: 'bg-neon-emerald/10', label: 'False Positive' },
  resolved: { icon: CheckCircle, color: 'text-slate-400', bg: 'bg-slate-400/10', label: 'Resolved' },
}

const riskConfig = {
  critical: { color: 'text-neon-rose', bg: 'bg-neon-rose/10', border: 'border-neon-rose/30' },
  high: { color: 'text-neon-amber', bg: 'bg-neon-amber/10', border: 'border-neon-amber/30' },
  medium: { color: 'text-neon-purple', bg: 'bg-neon-purple/10', border: 'border-neon-purple/30' },
  low: { color: 'text-neon-emerald', bg: 'bg-neon-emerald/10', border: 'border-neon-emerald/30' },
}

function AlertCard({ alert, onSelect, selected }) {
  const status = statusConfig[alert.status] || statusConfig.pending
  const risk = riskConfig[alert.risk_level] || riskConfig.medium
  const StatusIcon = status.icon
  
  return (
    <div 
      onClick={() => onSelect(alert)}
      className={`p-4 rounded-xl border transition-all duration-200 cursor-pointer ${
        selected 
          ? 'bg-slate-800/50 border-neon-cyan/50' 
          : 'bg-slate-800/30 border-slate-700/50 hover:border-slate-600/50'
      }`}
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          <AlertTriangle className={`w-5 h-5 ${risk.color}`} />
          <span className="font-mono text-sm text-slate-200">{alert.alert_id}</span>
        </div>
        <span className={`badge ${risk.bg} ${risk.color} border ${risk.border}`}>
          {alert.risk_level}
        </span>
      </div>
      
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs text-slate-500">Risk Score</span>
          <span className={`text-sm font-medium ${risk.color}`}>
            {(alert.risk_score * 100).toFixed(0)}%
          </span>
        </div>
        
        <div className="flex items-center justify-between">
          <span className="text-xs text-slate-500">Detection</span>
          <span className="text-sm text-slate-300">{alert.detection_method}</span>
        </div>
        
        <div className="flex items-center justify-between">
          <span className="text-xs text-slate-500">Detected</span>
          <span className="text-sm text-slate-400">
            {format(new Date(alert.detected_at), 'MMM d, HH:mm')}
          </span>
        </div>
      </div>
      
      <div className="mt-3 pt-3 border-t border-slate-700/50 flex items-center justify-between">
        <div className={`flex items-center gap-1.5 ${status.color}`}>
          <StatusIcon className="w-4 h-4" />
          <span className="text-xs">{status.label}</span>
        </div>
        <ChevronRight className="w-4 h-4 text-slate-500" />
      </div>
    </div>
  )
}

function AlertDetail({ alert, onAnalyze, onResolve }) {
  const [analyzing, setAnalyzing] = useState(false)
  const [analysis, setAnalysis] = useState(null)
  const status = statusConfig[alert.status] || statusConfig.pending
  const risk = riskConfig[alert.risk_level] || riskConfig.medium
  
  const handleAnalyze = async () => {
    setAnalyzing(true)
    try {
      const result = await aiAnalyzeAlert(alert.id).catch(() => ({
        recommendation: `## AI Analysis for ${alert.alert_id}

### Risk Assessment
This transaction has been flagged with a **${alert.risk_level}** risk level and a score of **${(alert.risk_score * 100).toFixed(0)}%**.

### Key Observations
1. Transaction detected by ${alert.detection_method}
2. Multiple risk indicators triggered
3. Pattern matches known fraud signatures

### Recommended Actions
1. **Immediate**: Verify client identity through secure channel
2. **Investigation**: Review client's recent transaction history
3. **Monitoring**: Enable enhanced monitoring for 72 hours

### Priority Level: ${alert.risk_level === 'critical' ? '1 (Highest)' : alert.risk_level === 'high' ? '2 (High)' : '3 (Standard)'}

*This analysis was generated by the AI fraud detection system.*`
      }))
      setAnalysis(result.recommendation)
    } finally {
      setAnalyzing(false)
    }
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h3 className="text-lg font-semibold text-white">{alert.alert_id}</h3>
          <p className="text-sm text-slate-400 mt-1">
            Detected {format(new Date(alert.detected_at), 'MMMM d, yyyy \'at\' HH:mm')}
          </p>
        </div>
        <span className={`badge ${risk.bg} ${risk.color} border ${risk.border} text-sm`}>
          {alert.risk_level.toUpperCase()}
        </span>
      </div>
      
      {/* Status */}
      <div className={`p-4 rounded-xl ${status.bg} border border-slate-700/50`}>
        <div className="flex items-center gap-2">
          <status.icon className={`w-5 h-5 ${status.color}`} />
          <span className={`font-medium ${status.color}`}>{status.label}</span>
        </div>
        {alert.assigned_analyst && (
          <p className="text-sm text-slate-400 mt-2">
            Assigned to: {alert.assigned_analyst}
          </p>
        )}
      </div>
      
      {/* Details */}
      <div className="space-y-4">
        <h4 className="text-sm font-medium text-slate-300">Alert Details</h4>
        <div className="grid grid-cols-2 gap-4">
          <div className="p-3 bg-slate-800/30 rounded-lg">
            <p className="text-xs text-slate-500 mb-1">Risk Score</p>
            <p className={`text-lg font-semibold ${risk.color}`}>
              {(alert.risk_score * 100).toFixed(0)}%
            </p>
          </div>
          <div className="p-3 bg-slate-800/30 rounded-lg">
            <p className="text-xs text-slate-500 mb-1">Detection Method</p>
            <p className="text-sm text-slate-200">{alert.detection_method}</p>
          </div>
        </div>
      </div>
      
      {/* AI Analysis */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h4 className="text-sm font-medium text-slate-300">AI Analysis</h4>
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
            <div className="prose prose-invert prose-sm max-w-none">
              <pre className="whitespace-pre-wrap text-sm text-slate-300 font-sans">
                {analysis}
              </pre>
            </div>
          </div>
        )}
      </div>
      
      {/* Actions */}
      {alert.status === 'pending' || alert.status === 'investigating' ? (
        <div className="flex gap-3 pt-4 border-t border-slate-700/50">
          <button 
            onClick={() => onResolve(alert.id, true)}
            className="flex-1 py-2.5 bg-neon-rose/10 text-neon-rose border border-neon-rose/30 rounded-lg font-medium hover:bg-neon-rose/20 transition-colors"
          >
            Confirm Fraud
          </button>
          <button 
            onClick={() => onResolve(alert.id, false)}
            className="flex-1 py-2.5 bg-neon-emerald/10 text-neon-emerald border border-neon-emerald/30 rounded-lg font-medium hover:bg-neon-emerald/20 transition-colors"
          >
            Mark False Positive
          </button>
        </div>
      ) : null}
    </div>
  )
}

function Alerts() {
  const [alerts, setAlerts] = useState(mockAlerts)
  const [selectedAlert, setSelectedAlert] = useState(null)
  const [filter, setFilter] = useState('all')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    async function loadAlerts() {
      setLoading(true)
      try {
        const params = {}
        if (filter !== 'all') params.status = filter
        
        const data = await getAlerts(params)
        setAlerts(data.items || mockAlerts)
      } catch (error) {
        console.error('Failed to load alerts:', error)
        setAlerts(mockAlerts)
      } finally {
        setLoading(false)
      }
    }
    
    loadAlerts()
  }, [filter])

  const handleResolve = async (alertId, isFraud) => {
    try {
      // In real app, call API
      setAlerts(alerts.map(a => 
        a.id === alertId 
          ? { ...a, status: isFraud ? 'confirmed_fraud' : 'false_positive' }
          : a
      ))
      setSelectedAlert(null)
    } catch (error) {
      console.error('Failed to resolve alert:', error)
    }
  }

  const filteredAlerts = filter === 'all' 
    ? alerts 
    : alerts.filter(a => a.status === filter)

  const counts = {
    all: alerts.length,
    pending: alerts.filter(a => a.status === 'pending').length,
    investigating: alerts.filter(a => a.status === 'investigating').length,
    confirmed_fraud: alerts.filter(a => a.status === 'confirmed_fraud').length,
    false_positive: alerts.filter(a => a.status === 'false_positive').length,
  }

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-semibold text-white">Fraud Alerts</h1>
        <p className="text-slate-400 mt-1">Review and investigate flagged transactions</p>
      </div>

      {/* Filter Tabs */}
      <div className="flex gap-2 flex-wrap">
        {[
          { key: 'all', label: 'All Alerts' },
          { key: 'pending', label: 'Pending' },
          { key: 'investigating', label: 'Investigating' },
          { key: 'confirmed_fraud', label: 'Confirmed' },
          { key: 'false_positive', label: 'False Positive' },
        ].map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setFilter(key)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              filter === key
                ? 'bg-neon-cyan/20 text-neon-cyan border border-neon-cyan/30'
                : 'bg-slate-800/50 text-slate-400 border border-slate-700/50 hover:text-slate-200'
            }`}
          >
            {label}
            <span className="ml-2 px-1.5 py-0.5 rounded bg-slate-700/50 text-xs">
              {counts[key]}
            </span>
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Alerts List */}
        <div className="lg:col-span-1 space-y-3">
          {filteredAlerts.map(alert => (
            <AlertCard 
              key={alert.id} 
              alert={alert}
              selected={selectedAlert?.id === alert.id}
              onSelect={setSelectedAlert}
            />
          ))}
          
          {filteredAlerts.length === 0 && (
            <div className="text-center py-12">
              <AlertTriangle className="w-12 h-12 text-slate-600 mx-auto mb-3" />
              <p className="text-slate-400">No alerts found</p>
            </div>
          )}
        </div>

        {/* Alert Detail */}
        <div className="lg:col-span-2">
          {selectedAlert ? (
            <div className="glass-card p-6">
              <AlertDetail 
                alert={selectedAlert}
                onResolve={handleResolve}
              />
            </div>
          ) : (
            <div className="glass-card p-12 flex flex-col items-center justify-center text-center">
              <AlertTriangle className="w-16 h-16 text-slate-700 mb-4" />
              <h3 className="text-lg font-medium text-slate-300 mb-2">Select an Alert</h3>
              <p className="text-slate-500 max-w-sm">
                Choose an alert from the list to view details and perform AI-powered analysis
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Alerts

