import { useState, useEffect } from 'react'
import { 
  TrendingUp, 
  TrendingDown, 
  AlertTriangle, 
  DollarSign,
  Activity,
  Shield,
  Users,
  Clock
} from 'lucide-react'
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar
} from 'recharts'
import { getDashboardStats, getRiskDistribution, getFraudTrends, getTopRisks } from '../api'

// Mock data for demo
const mockStats = {
  total_transactions: 12847,
  total_amount: 45678234.56,
  total_alerts: 342,
  pending_alerts: 48,
  high_risk_alerts: 12,
  false_positive_rate: 18.5,
  detection_rate: 2.66,
  transactions_change: 12.5,
  alerts_change: -8.3,
  amount_change: 15.2,
}

const mockRiskDistribution = {
  low: 180,
  medium: 95,
  high: 52,
  critical: 15,
}

const mockTrends = Array.from({ length: 30 }, (_, i) => ({
  date: new Date(Date.now() - (29 - i) * 24 * 60 * 60 * 1000).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
  alerts: Math.floor(Math.random() * 20) + 5,
  amount: Math.floor(Math.random() * 500000) + 100000,
}))

const mockTopRisks = {
  top_risk_clients: [
    { client_id: 'CLT-A1B2C3D4', name: 'John Smith', risk_score: 0.92, flagged_transactions: 8 },
    { client_id: 'CLT-E5F6G7H8', name: 'Jane Doe', risk_score: 0.85, flagged_transactions: 5 },
    { client_id: 'CLT-I9J0K1L2', name: 'Bob Wilson', risk_score: 0.78, flagged_transactions: 4 },
  ],
  high_risk_alerts: [
    { alert_id: 'ALT-001', risk_level: 'critical', risk_score: 0.95, status: 'pending' },
    { alert_id: 'ALT-002', risk_level: 'critical', risk_score: 0.91, status: 'investigating' },
    { alert_id: 'ALT-003', risk_level: 'high', risk_score: 0.82, status: 'pending' },
  ],
}

const RISK_COLORS = {
  critical: '#ff3366',
  high: '#ffb800',
  medium: '#8b5cf6',
  low: '#00ff9d',
}

function StatCard({ title, value, change, icon: Icon, trend, color = 'cyan' }) {
  const isPositive = change >= 0
  const TrendIcon = isPositive ? TrendingUp : TrendingDown
  
  return (
    <div className="stat-card group">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-slate-400 mb-1">{title}</p>
          <p className={`text-2xl font-semibold text-neon-${color}`}>{value}</p>
        </div>
        <div className={`p-2.5 rounded-xl bg-neon-${color}/10 text-neon-${color}`}>
          <Icon className="w-5 h-5" />
        </div>
      </div>
      {change !== undefined && (
        <div className={`mt-3 flex items-center gap-1 text-sm ${isPositive ? 'text-neon-emerald' : 'text-neon-rose'}`}>
          <TrendIcon className="w-4 h-4" />
          <span>{Math.abs(change)}%</span>
          <span className="text-slate-500 ml-1">vs last period</span>
        </div>
      )}
    </div>
  )
}

function RiskBadge({ level }) {
  const config = {
    critical: 'risk-critical',
    high: 'risk-high',
    medium: 'risk-medium',
    low: 'risk-low',
  }
  
  return (
    <span className={`badge ${config[level] || config.low}`}>
      {level}
    </span>
  )
}

function Dashboard() {
  const [stats, setStats] = useState(mockStats)
  const [riskDist, setRiskDist] = useState(mockRiskDistribution)
  const [trends, setTrends] = useState(mockTrends)
  const [topRisks, setTopRisks] = useState(mockTopRisks)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function loadData() {
      try {
        const [statsData, riskData, trendsData, risksData] = await Promise.all([
          getDashboardStats().catch(() => mockStats),
          getRiskDistribution().catch(() => mockRiskDistribution),
          getFraudTrends().catch(() => ({ alerts_over_time: mockTrends })),
          getTopRisks().catch(() => mockTopRisks),
        ])
        
        setStats(statsData)
        setRiskDist(riskData)
        setTrends(trendsData.alerts_over_time || mockTrends)
        setTopRisks(risksData)
      } catch (error) {
        console.error('Failed to load dashboard data:', error)
      } finally {
        setLoading(false)
      }
    }
    
    loadData()
  }, [])

  const pieData = [
    { name: 'Critical', value: riskDist.critical, color: RISK_COLORS.critical },
    { name: 'High', value: riskDist.high, color: RISK_COLORS.high },
    { name: 'Medium', value: riskDist.medium, color: RISK_COLORS.medium },
    { name: 'Low', value: riskDist.low, color: RISK_COLORS.low },
  ]

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-semibold text-white">Dashboard</h1>
        <p className="text-slate-400 mt-1">Real-time fraud detection overview</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Transactions"
          value={stats.total_transactions?.toLocaleString()}
          change={stats.transactions_change}
          icon={Activity}
          color="cyan"
        />
        <StatCard
          title="Transaction Volume"
          value={`$${(stats.total_amount / 1000000).toFixed(2)}M`}
          change={stats.amount_change}
          icon={DollarSign}
          color="emerald"
        />
        <StatCard
          title="Fraud Alerts"
          value={stats.total_alerts}
          change={stats.alerts_change}
          icon={AlertTriangle}
          color="amber"
        />
        <StatCard
          title="Pending Review"
          value={stats.pending_alerts}
          icon={Clock}
          color="purple"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Alert Trends Chart */}
        <div className="lg:col-span-2 glass-card p-6">
          <h3 className="text-lg font-medium text-white mb-4">Alert Trends</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trends}>
                <defs>
                  <linearGradient id="colorAlerts" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00d4ff" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#00d4ff" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis 
                  dataKey="date" 
                  stroke="#64748b" 
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis 
                  stroke="#64748b" 
                  fontSize={12}
                  tickLine={false}
                  axisLine={false}
                />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px',
                    color: '#f1f5f9'
                  }}
                />
                <Area 
                  type="monotone" 
                  dataKey="alerts" 
                  stroke="#00d4ff" 
                  strokeWidth={2}
                  fillOpacity={1} 
                  fill="url(#colorAlerts)" 
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Risk Distribution */}
        <div className="glass-card p-6">
          <h3 className="text-lg font-medium text-white mb-4">Risk Distribution</h3>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={index} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px',
                    color: '#f1f5f9'
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-2 mt-4">
            {pieData.map((item) => (
              <div key={item.name} className="flex items-center gap-2">
                <div 
                  className="w-3 h-3 rounded-full" 
                  style={{ backgroundColor: item.color }}
                />
                <span className="text-sm text-slate-400">{item.name}</span>
                <span className="text-sm font-medium text-slate-200 ml-auto">{item.value}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Bottom Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* High Risk Alerts */}
        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-white">High Priority Alerts</h3>
            <span className="badge risk-critical">{stats.high_risk_alerts} critical</span>
          </div>
          <div className="space-y-3">
            {topRisks.high_risk_alerts?.map((alert) => (
              <div 
                key={alert.alert_id}
                className="flex items-center justify-between p-3 bg-slate-800/30 rounded-lg border border-slate-700/50 hover:border-neon-cyan/30 transition-colors cursor-pointer"
              >
                <div className="flex items-center gap-3">
                  <AlertTriangle className={`w-5 h-5 ${alert.risk_level === 'critical' ? 'text-neon-rose' : 'text-neon-amber'}`} />
                  <div>
                    <p className="text-sm font-medium text-slate-200">{alert.alert_id}</p>
                    <p className="text-xs text-slate-500">Score: {(alert.risk_score * 100).toFixed(0)}%</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <RiskBadge level={alert.risk_level} />
                  <span className="text-xs text-slate-500 capitalize">{alert.status}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Top Risk Clients */}
        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-white">Top Risk Clients</h3>
            <Users className="w-5 h-5 text-slate-400" />
          </div>
          <div className="space-y-3">
            {topRisks.top_risk_clients?.map((client, index) => (
              <div 
                key={client.client_id}
                className="flex items-center justify-between p-3 bg-slate-800/30 rounded-lg border border-slate-700/50 hover:border-neon-cyan/30 transition-colors cursor-pointer"
              >
                <div className="flex items-center gap-3">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-semibold ${
                    index === 0 ? 'bg-neon-rose/20 text-neon-rose' :
                    index === 1 ? 'bg-neon-amber/20 text-neon-amber' :
                    'bg-neon-purple/20 text-neon-purple'
                  }`}>
                    {index + 1}
                  </div>
                  <div>
                    <p className="text-sm font-medium text-slate-200">{client.name}</p>
                    <p className="text-xs text-slate-500">{client.client_id}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-neon-rose">{(client.risk_score * 100).toFixed(0)}%</p>
                  <p className="text-xs text-slate-500">{client.flagged_transactions} flagged</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="glass-card p-5 flex items-center gap-4">
          <div className="p-3 rounded-xl bg-neon-emerald/10">
            <Shield className="w-6 h-6 text-neon-emerald" />
          </div>
          <div>
            <p className="text-sm text-slate-400">Detection Rate</p>
            <p className="text-xl font-semibold text-white">{stats.detection_rate}%</p>
          </div>
        </div>
        <div className="glass-card p-5 flex items-center gap-4">
          <div className="p-3 rounded-xl bg-neon-amber/10">
            <AlertTriangle className="w-6 h-6 text-neon-amber" />
          </div>
          <div>
            <p className="text-sm text-slate-400">False Positive Rate</p>
            <p className="text-xl font-semibold text-white">{stats.false_positive_rate}%</p>
          </div>
        </div>
        <div className="glass-card p-5 flex items-center gap-4">
          <div className="p-3 rounded-xl bg-neon-cyan/10">
            <Activity className="w-6 h-6 text-neon-cyan" />
          </div>
          <div>
            <p className="text-sm text-slate-400">Avg. Resolution Time</p>
            <p className="text-xl font-semibold text-white">4.2 hours</p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard

