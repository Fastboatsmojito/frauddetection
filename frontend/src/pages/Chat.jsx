import { useState, useRef, useEffect } from 'react'
import { 
  Send, 
  Bot, 
  User, 
  Sparkles,
  Plus,
  History,
  AlertTriangle,
  ArrowRightLeft,
  Users,
  Loader2
} from 'lucide-react'
import { sendChatMessage, getChatSessions } from '../api'

const suggestions = [
  { icon: AlertTriangle, text: 'What are the top fraud patterns this week?', color: 'text-neon-rose' },
  { icon: ArrowRightLeft, text: 'Analyze recent high-risk transactions', color: 'text-neon-amber' },
  { icon: Users, text: 'Show me clients with increasing risk scores', color: 'text-neon-purple' },
  { icon: Sparkles, text: 'Explain the fraud detection rules', color: 'text-neon-cyan' },
]

function MessageBubble({ message, isUser }) {
  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        isUser 
          ? 'bg-gradient-to-br from-neon-purple to-neon-cyan' 
          : 'bg-gradient-to-br from-neon-cyan to-neon-emerald'
      }`}>
        {isUser ? <User className="w-4 h-4 text-white" /> : <Bot className="w-4 h-4 text-slate-900" />}
      </div>
      <div className={`max-w-[80%] ${isUser ? 'text-right' : ''}`}>
        <div className={`inline-block p-4 rounded-2xl ${
          isUser 
            ? 'bg-neon-cyan/10 border border-neon-cyan/20 text-slate-100' 
            : 'bg-slate-800/50 border border-slate-700/50 text-slate-200'
        }`}>
          <div className="prose prose-invert prose-sm max-w-none">
            <pre className="whitespace-pre-wrap text-sm font-sans m-0 bg-transparent p-0">
              {message.content}
            </pre>
          </div>
        </div>
        <p className="text-xs text-slate-500 mt-1.5 px-1">
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </p>
      </div>
    </div>
  )
}

function Chat() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: 'assistant',
      content: `Welcome to the Fraud Detection AI Assistant! 🛡️

I'm here to help you investigate fraud cases, analyze transaction patterns, and provide insights based on your data.

**Here's what I can help you with:**

• **Transaction Analysis**: Ask me about specific transactions or patterns
• **Client Risk Profiles**: Get detailed risk assessments for clients
• **Fraud Trends**: Understand emerging fraud patterns in your data
• **Investigation Support**: Get recommendations for handling alerts

Feel free to ask me anything about fraud detection and analysis!`,
      timestamp: new Date().toISOString(),
    }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async (text = input) => {
    if (!text.trim() || loading) return
    
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: text.trim(),
      timestamp: new Date().toISOString(),
    }
    
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)
    
    try {
      const response = await sendChatMessage(text, sessionId).catch(() => ({
        session_id: sessionId || 'CHAT-DEMO',
        message: generateMockResponse(text),
      }))
      
      setSessionId(response.session_id)
      
      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.message,
        timestamp: new Date().toISOString(),
      }
      
      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      console.error('Chat error:', error)
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString(),
      }])
    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }

  const generateMockResponse = (query) => {
    const q = query.toLowerCase()
    
    if (q.includes('fraud pattern') || q.includes('trend')) {
      return `## Fraud Pattern Analysis 📊

Based on the data from the past week, here are the key fraud patterns I've identified:

### Top Fraud Patterns

1. **Wire Transfer Fraud (38%)**
   - Average amount: $25,000
   - Common destination: Eastern Europe, Southeast Asia
   - Time: Usually outside business hours (11 PM - 4 AM)

2. **Card-Not-Present Fraud (28%)**
   - Multiple failed attempts followed by success
   - New device/IP patterns
   - Often targets high-value merchants

3. **Account Takeover (22%)**
   - Password reset followed by immediate transaction
   - Location mismatch from typical patterns
   - Device fingerprint changes

### Recommendations
- Enable additional verification for wire transfers > $10,000
- Implement velocity checks for card transactions
- Monitor password reset + transaction sequences

Would you like me to dive deeper into any of these patterns?`
    }
    
    if (q.includes('high-risk') || q.includes('transaction')) {
      return `## High-Risk Transaction Analysis 🔍

I've analyzed recent high-risk transactions and here's what I found:

### Summary
- **Total flagged**: 48 transactions in the last 24 hours
- **Critical alerts**: 12 requiring immediate review
- **Total value at risk**: $1.2M

### Top 5 Concerning Transactions

| ID | Amount | Risk Score | Indicators |
|---|---|---|---|
| TX-001 | $45,000 | 95% | New device, unusual location |
| TX-002 | $32,000 | 92% | Velocity anomaly |
| TX-003 | $28,500 | 88% | Cross-border, odd hours |
| TX-004 | $21,000 | 85% | Crypto exchange |
| TX-005 | $18,750 | 82% | Multiple rule triggers |

### Common Risk Indicators
- 67% involve new devices or IP addresses
- 45% are international transactions
- 38% occurred during non-business hours

Shall I provide detailed analysis for any specific transaction?`
    }
    
    if (q.includes('client') || q.includes('risk score')) {
      return `## Client Risk Analysis 👥

Here are clients showing concerning risk score changes:

### Escalating Risk Profiles

1. **John Smith (CLT-A1B2C3D4)**
   - Risk: 85% → Up from 62% last month
   - Flagged: 8 transactions
   - Concern: Multiple international wire transfers

2. **Diana Ross (CLT-U1V2W3X4)**
   - Risk: 92% → Up from 45% last week
   - Flagged: 12 transactions
   - Concern: Sudden change in transaction patterns

3. **Bob Wilson (CLT-I9J0K1L2)**
   - Risk: 72% → Up from 55% last month
   - Flagged: 5 transactions
   - Concern: Cross-border transactions to high-risk regions

### Recommended Actions
1. Immediate outreach to verify recent activity
2. Enable enhanced transaction monitoring
3. Consider temporary limits on high-risk operations

Would you like me to generate a detailed report for any of these clients?`
    }
    
    if (q.includes('rule') || q.includes('detection')) {
      return `## Fraud Detection Rules Explained 📋

Our system uses multiple layers of detection rules:

### Rule Categories

**1. Amount-Based Rules**
- High Amount: Flags transactions > $10,000
- Just-Under-Limit: Catches structuring attempts ($9,900-$10,100)
- Unusual Large: 3x above client's average

**2. Velocity Rules**
- Rapid Transactions: > 5 transactions in 10 minutes
- Daily Limit: > 20 transactions per day
- Amount Velocity: > $50,000 in 24 hours

**3. Geographic Rules**
- Location Mismatch: Transaction location ≠ usual pattern
- High-Risk Country: Known fraud-prone regions
- Impossible Travel: Location change < travel time

**4. Behavioral Rules**
- New Device: First-time device/IP
- Odd Hours: Transactions between 11 PM - 5 AM
- Pattern Break: Significant deviation from history

**5. Merchant Rules**
- High-Risk Category: Gambling, crypto, money transfer
- Suspicious Merchant: Known fraud-associated merchants

### How Rules Combine
Each triggered rule adds to the risk score. Multiple rules can elevate a transaction from Low → Medium → High → Critical risk.

Want me to explain how any specific rule works in detail?`
    }
    
    return `I understand you're asking about fraud analysis. Let me help you with that.

Based on your question, here are some insights:

**Key Points:**
- I can analyze transactions, alerts, and client profiles
- I provide evidence-based recommendations
- I help prioritize investigation tasks

**What I can do:**
1. Analyze specific transactions for fraud indicators
2. Review client risk profiles and history
3. Explain fraud detection rules and patterns
4. Generate investigation recommendations

Could you please provide more specific details about what you'd like to analyze? For example:
- A specific transaction ID
- A client profile
- A time period for trend analysis
- A particular fraud pattern

I'm here to support your fraud investigation workflow!`
  }

  const handleSuggestionClick = (text) => {
    handleSend(text)
  }

  const handleNewChat = () => {
    setSessionId(null)
    setMessages([{
      id: Date.now(),
      role: 'assistant',
      content: `Starting a new conversation! 🛡️

How can I assist you with fraud detection today?`,
      timestamp: new Date().toISOString(),
    }])
  }

  return (
    <div className="h-[calc(100vh-140px)] flex gap-6 animate-fade-in">
      {/* Sidebar */}
      <div className="w-64 flex-shrink-0 glass-card p-4 flex flex-col">
        <button 
          onClick={handleNewChat}
          className="btn-primary w-full flex items-center justify-center gap-2 mb-4"
        >
          <Plus className="w-4 h-4" />
          New Chat
        </button>
        
        <div className="flex-1 overflow-y-auto">
          <h3 className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-3 flex items-center gap-2">
            <History className="w-4 h-4" />
            Quick Prompts
          </h3>
          <div className="space-y-2">
            {suggestions.map((s, i) => (
              <button
                key={i}
                onClick={() => handleSuggestionClick(s.text)}
                className="w-full p-3 text-left bg-slate-800/30 hover:bg-slate-800/50 rounded-lg border border-slate-700/50 hover:border-slate-600/50 transition-all group"
              >
                <div className="flex items-start gap-2">
                  <s.icon className={`w-4 h-4 mt-0.5 ${s.color}`} />
                  <span className="text-sm text-slate-300 group-hover:text-slate-100">
                    {s.text}
                  </span>
                </div>
              </button>
            ))}
          </div>
        </div>
        
        <div className="pt-4 border-t border-slate-700/50">
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <Sparkles className="w-4 h-4 text-neon-cyan" />
            <span>Powered by Azure OpenAI</span>
          </div>
        </div>
      </div>

      {/* Chat Area */}
      <div className="flex-1 glass-card flex flex-col overflow-hidden">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {messages.map((message) => (
            <MessageBubble 
              key={message.id} 
              message={message} 
              isUser={message.role === 'user'} 
            />
          ))}
          
          {loading && (
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-neon-cyan to-neon-emerald flex items-center justify-center">
                <Bot className="w-4 h-4 text-slate-900" />
              </div>
              <div className="p-4 bg-slate-800/50 border border-slate-700/50 rounded-2xl">
                <div className="flex items-center gap-2 text-slate-400">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span className="text-sm">Analyzing...</span>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="p-4 border-t border-slate-700/50">
          <form 
            onSubmit={(e) => { e.preventDefault(); handleSend(); }}
            className="flex gap-3"
          >
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about fraud patterns, transactions, or clients..."
              className="flex-1 input-field"
              disabled={loading}
            />
            <button 
              type="submit"
              disabled={!input.trim() || loading}
              className="btn-primary px-6 flex items-center gap-2"
            >
              <Send className="w-4 h-4" />
              Send
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}

export default Chat

