"""AI-powered fraud analysis service using Azure OpenAI."""

import json
from typing import List, Dict, Optional
from datetime import datetime

from openai import AsyncAzureOpenAI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..config import get_settings
from ..models import Transaction, FraudAlert, Client, ChatSession, ChatMessage

settings = get_settings()


class AIAnalysisService:
    """Service for AI-powered fraud analysis using Azure OpenAI."""
    
    SYSTEM_PROMPT = """You are an expert fraud analyst AI assistant for a financial institution. 
Your role is to help human analysts investigate potential fraud cases by:

1. Analyzing transaction patterns and identifying suspicious behaviors
2. Providing contextual insights about transactions and clients
3. Recommending investigation actions based on evidence
4. Explaining fraud indicators in clear, actionable terms
5. Helping prioritize cases based on risk level and potential impact

When analyzing transactions, consider:
- Transaction amount relative to client's history
- Geographic patterns and anomalies
- Timing patterns (unusual hours, velocity)
- Device and IP address patterns
- Merchant category risks
- Client risk profile and history

Always provide evidence-based analysis and avoid speculation.
Format your responses clearly with sections when appropriate.
If you need more information, ask specific questions."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.client = None
        if settings.AZURE_OPENAI_ENDPOINT and settings.AZURE_OPENAI_API_KEY:
            self.client = AsyncAzureOpenAI(
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_key=settings.AZURE_OPENAI_API_KEY,
                api_version=settings.AZURE_OPENAI_API_VERSION,
            )
    
    async def analyze_transaction(self, transaction_id: int) -> Dict:
        """Generate AI analysis for a specific transaction."""
        # Fetch transaction with related data
        result = await self.db.execute(
            select(Transaction).where(Transaction.id == transaction_id)
        )
        transaction = result.scalar_one_or_none()
        
        if not transaction:
            return {"error": "Transaction not found"}
        
        # Get client profile
        result = await self.db.execute(
            select(Client).where(Client.id == transaction.client_id)
        )
        client = result.scalar_one_or_none()
        
        # Get related fraud alerts
        result = await self.db.execute(
            select(FraudAlert).where(FraudAlert.transaction_id == transaction_id)
        )
        alerts = result.scalars().all()
        
        # Prepare context
        context = self._prepare_transaction_context(transaction, client, alerts)
        
        # Generate AI analysis
        analysis = await self._generate_analysis(
            f"Analyze this transaction for potential fraud:\n\n{context}"
        )
        
        return {
            "transaction_id": transaction.transaction_id,
            "analysis": analysis,
            "generated_at": datetime.utcnow().isoformat(),
        }
    
    async def analyze_client(self, client_id: int) -> Dict:
        """Generate AI analysis for a client's risk profile."""
        result = await self.db.execute(
            select(Client).where(Client.id == client_id)
        )
        client = result.scalar_one_or_none()
        
        if not client:
            return {"error": "Client not found"}
        
        # Get recent transactions
        result = await self.db.execute(
            select(Transaction)
            .where(Transaction.client_id == client_id)
            .order_by(Transaction.transaction_date.desc())
            .limit(20)
        )
        transactions = result.scalars().all()
        
        # Prepare context
        context = self._prepare_client_context(client, transactions)
        
        analysis = await self._generate_analysis(
            f"Analyze this client's risk profile and transaction patterns:\n\n{context}"
        )
        
        return {
            "client_id": client.client_id,
            "analysis": analysis,
            "generated_at": datetime.utcnow().isoformat(),
        }
    
    async def chat(
        self,
        message: str,
        session_id: Optional[str] = None,
        analyst_id: str = "default",
        context_type: Optional[str] = None,
        context_id: Optional[str] = None,
    ) -> Dict:
        """Handle chat interaction with context-aware responses."""
        # Get or create session
        session = await self._get_or_create_session(
            session_id, analyst_id, context_type, context_id
        )
        
        # Get chat history
        messages = await self._get_chat_messages(session.id)
        
        # Add context if provided
        system_content = self.SYSTEM_PROMPT
        if context_type and context_id:
            context = await self._get_context(context_type, context_id)
            if context:
                system_content += f"\n\nCurrent context:\n{context}"
        
        # Prepare messages for API
        api_messages = [{"role": "system", "content": system_content}]
        for msg in messages:
            api_messages.append({"role": msg.role, "content": msg.content})
        api_messages.append({"role": "user", "content": message})
        
        # Generate response
        response_text, tokens = await self._generate_chat_response(api_messages)
        
        # Save messages
        user_msg = ChatMessage(
            session_id=session.id,
            role="user",
            content=message,
            timestamp=datetime.utcnow(),
        )
        assistant_msg = ChatMessage(
            session_id=session.id,
            role="assistant",
            content=response_text,
            tokens_used=tokens,
            model_used=settings.AZURE_OPENAI_DEPLOYMENT,
            timestamp=datetime.utcnow(),
        )
        
        self.db.add(user_msg)
        self.db.add(assistant_msg)
        await self.db.commit()
        
        return {
            "session_id": session.session_id,
            "message": response_text,
            "tokens_used": tokens,
        }
    
    async def generate_recommendation(self, alert_id: int) -> str:
        """Generate AI recommendation for handling a fraud alert."""
        result = await self.db.execute(
            select(FraudAlert).where(FraudAlert.id == alert_id)
        )
        alert = result.scalar_one_or_none()
        
        if not alert:
            return "Alert not found"
        
        # Get transaction
        result = await self.db.execute(
            select(Transaction).where(Transaction.id == alert.transaction_id)
        )
        transaction = result.scalar_one_or_none()
        
        # Get client
        result = await self.db.execute(
            select(Client).where(Client.id == transaction.client_id)
        )
        client = result.scalar_one_or_none()
        
        context = f"""
Alert ID: {alert.alert_id}
Risk Level: {alert.risk_level.value}
Risk Score: {alert.risk_score:.2f}
Detection Method: {alert.detection_method}
Triggered Rules: {alert.detection_rules}

Transaction:
- ID: {transaction.transaction_id}
- Amount: ${transaction.amount:,.2f}
- Type: {transaction.type.value}
- Location: {transaction.location_city}, {transaction.location_country}
- Merchant: {transaction.merchant_name} ({transaction.merchant_category})

Client:
- ID: {client.client_id if client else 'Unknown'}
- Risk Score: {client.risk_score if client else 'N/A'}
- Total Transactions: {client.total_transactions if client else 'N/A'}
- Flagged History: {client.flagged_transactions if client else 'N/A'}
"""
        
        prompt = f"""Based on this fraud alert, provide a specific recommendation for the analyst:

{context}

Provide:
1. Recommended immediate action
2. Key areas to investigate
3. Priority level (1-5, where 1 is highest)
4. Suggested next steps"""

        return await self._generate_analysis(prompt)
    
    def _prepare_transaction_context(
        self, 
        transaction: Transaction,
        client: Optional[Client],
        alerts: List[FraudAlert],
    ) -> str:
        """Prepare transaction context for AI analysis."""
        context = f"""
Transaction Details:
- ID: {transaction.transaction_id}
- Type: {transaction.type.value}
- Amount: ${transaction.amount:,.2f} {transaction.currency}
- Date: {transaction.transaction_date.isoformat()}
- Risk Score: {transaction.risk_score:.2f}
- Flagged: {'Yes' if transaction.is_flagged else 'No'}

Sender Account: {transaction.sender_account or 'N/A'}
Receiver Account: {transaction.receiver_account or 'N/A'}

Location: {transaction.location_city or 'Unknown'}, {transaction.location_country or 'Unknown'}
IP Address: {transaction.ip_address or 'N/A'}
Device ID: {transaction.device_id or 'N/A'}

Merchant: {transaction.merchant_name or 'N/A'}
Merchant Category: {transaction.merchant_category or 'N/A'}
Description: {transaction.description or 'N/A'}
"""
        
        if client:
            context += f"""
Client Information:
- Client ID: {client.client_id}
- Name: {client.full_name}
- Account Type: {client.account_type}
- Risk Score: {client.risk_score:.2f}
- Risk Category: {client.risk_category}
- Total Transactions: {client.total_transactions}
- Flagged Transactions: {client.flagged_transactions}
- KYC Verified: {'Yes' if client.kyc_verified else 'No'}
"""
        
        if alerts:
            context += "\nRelated Alerts:\n"
            for alert in alerts:
                context += f"""
- Alert {alert.alert_id}:
  Risk Level: {alert.risk_level.value}
  Status: {alert.status.value}
  Detection: {alert.detection_method}
  Rules: {alert.detection_rules}
"""
        
        return context
    
    def _prepare_client_context(
        self,
        client: Client,
        transactions: List[Transaction],
    ) -> str:
        """Prepare client context for AI analysis."""
        context = f"""
Client Profile:
- Client ID: {client.client_id}
- Name: {client.full_name}
- Email: {client.email}
- Location: {client.city}, {client.country}
- Account Type: {client.account_type}
- Account Status: {client.account_status}
- Registration Date: {client.registration_date.isoformat()}
- Last Activity: {client.last_activity.isoformat()}

Risk Profile:
- Risk Score: {client.risk_score:.2f}
- Risk Category: {client.risk_category}
- KYC Verified: {'Yes' if client.kyc_verified else 'No'}

Transaction Summary:
- Total Transactions: {client.total_transactions}
- Total Amount: ${client.total_amount:,.2f}
- Flagged Transactions: {client.flagged_transactions}

Recent Transactions:
"""
        for tx in transactions[:10]:
            context += f"- {tx.transaction_date.strftime('%Y-%m-%d')}: ${tx.amount:,.2f} ({tx.type.value}) - Risk: {tx.risk_score:.2f}\n"
        
        return context
    
    async def _get_or_create_session(
        self,
        session_id: Optional[str],
        analyst_id: str,
        context_type: Optional[str],
        context_id: Optional[str],
    ) -> ChatSession:
        """Get existing session or create new one."""
        if session_id:
            result = await self.db.execute(
                select(ChatSession).where(ChatSession.session_id == session_id)
            )
            session = result.scalar_one_or_none()
            if session:
                return session
        
        # Create new session
        new_session_id = f"CHAT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        session = ChatSession(
            session_id=new_session_id,
            analyst_id=analyst_id,
            context_type=context_type,
            context_id=context_id,
            status="active",
            started_at=datetime.utcnow(),
        )
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)
        
        return session
    
    async def _get_chat_messages(self, session_id: int) -> List[ChatMessage]:
        """Get chat messages for a session."""
        result = await self.db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.timestamp)
        )
        return result.scalars().all()
    
    async def _get_context(self, context_type: str, context_id: str) -> Optional[str]:
        """Get context based on type and ID."""
        if context_type == "transaction":
            result = await self.db.execute(
                select(Transaction).where(Transaction.transaction_id == context_id)
            )
            tx = result.scalar_one_or_none()
            if tx:
                return f"Discussing transaction {context_id}: ${tx.amount:,.2f} {tx.type.value}"
        
        elif context_type == "client":
            result = await self.db.execute(
                select(Client).where(Client.client_id == context_id)
            )
            client = result.scalar_one_or_none()
            if client:
                return f"Discussing client {context_id}: {client.full_name}"
        
        elif context_type == "alert":
            result = await self.db.execute(
                select(FraudAlert).where(FraudAlert.alert_id == context_id)
            )
            alert = result.scalar_one_or_none()
            if alert:
                return f"Discussing alert {context_id}: {alert.risk_level.value} risk"
        
        return None
    
    async def _generate_analysis(self, prompt: str) -> str:
        """Generate AI analysis using Azure OpenAI."""
        if not self.client:
            # Fallback mock response for testing without Azure OpenAI
            return self._generate_mock_analysis(prompt)
        
        try:
            response = await self.client.chat.completions.create(
                model=settings.AZURE_OPENAI_DEPLOYMENT,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=1000,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating analysis: {str(e)}"
    
    async def _generate_chat_response(
        self, 
        messages: List[Dict]
    ) -> tuple[str, int]:
        """Generate chat response using Azure OpenAI."""
        if not self.client:
            return self._generate_mock_chat_response(messages[-1]["content"]), 0
        
        try:
            response = await self.client.chat.completions.create(
                model=settings.AZURE_OPENAI_DEPLOYMENT,
                messages=messages,
                temperature=0.5,
                max_tokens=800,
            )
            return (
                response.choices[0].message.content,
                response.usage.total_tokens if response.usage else 0,
            )
        except Exception as e:
            return f"Error: {str(e)}", 0
    
    def _generate_mock_analysis(self, prompt: str) -> str:
        """Generate mock analysis for testing."""
        return """## Fraud Analysis Summary

### Risk Assessment
Based on the available data, this transaction exhibits several indicators that warrant investigation:

**Key Observations:**
1. **Transaction Amount**: The amount is notable and should be compared against the client's typical transaction history
2. **Location Data**: Geographic patterns should be verified against known client behavior
3. **Timing**: Transaction timing should be evaluated for anomalies

### Recommendations
1. **Immediate Action**: Review client's recent transaction history for patterns
2. **Verification**: Consider reaching out to the client for transaction confirmation
3. **Monitoring**: Flag the account for enhanced monitoring over the next 48 hours

### Risk Factors Identified
- Potential velocity anomaly (pending verification)
- Cross-reference with known fraud patterns recommended

**Confidence Level**: Medium
**Priority**: Standard review within 24 hours

---
*This is an AI-generated analysis. Human review and judgment are required for final decisions.*"""
    
    def _generate_mock_chat_response(self, message: str) -> str:
        """Generate mock chat response for testing."""
        return f"""I understand you're asking about fraud analysis. Here's my response:

Based on my analysis capabilities, I can help you with:

1. **Transaction Analysis**: I can review specific transactions for fraud indicators
2. **Client Risk Profiles**: I can assess client behavior patterns
3. **Alert Investigation**: I can help prioritize and investigate fraud alerts
4. **Pattern Recognition**: I can identify suspicious patterns across multiple data points

To provide more specific insights, please share:
- Transaction IDs you'd like me to analyze
- Client profiles to review
- Specific alerts requiring investigation

I'm here to support your fraud investigation workflow with evidence-based analysis and recommendations.

*Note: This is a demo response. Connect Azure OpenAI for full AI capabilities.*"""

