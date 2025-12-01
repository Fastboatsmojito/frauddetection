# 🛡️ Interactive Fraud Detection Analysis Tool

An AI-powered fraud detection and analysis platform built with Azure services, designed to help financial analysts identify and investigate fraudulent transactions in real-time.

![Architecture](https://img.shields.io/badge/Azure-Powered-0078D4?style=for-the-badge&logo=microsoft-azure)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

## 🏗️ Architecture

This application implements the Azure-based fraud detection architecture:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Real-time Transaction Processing                       │
│  ┌──────────────┐    ┌────────────┐    ┌─────────────────┐              │
│  │   Payment    │───▶│  Azure SQL │───▶│   Data Factory  │              │
│  │ Transactions │    │     DB     │    │                 │              │
│  └──────────────┘    └────────────┘    └────────┬────────┘              │
│                                                  │                        │
│  ┌──────────────┐                      ┌────────▼────────┐              │
│  │    Stock     │─────────────────────▶│    Microsoft    │              │
│  │   Trading    │                      │     Fabric      │              │
│  └──────────────┘                      └────────┬────────┘              │
│                                                  │                        │
│  ┌──────────────┐                      ┌────────▼────────┐              │
│  │    Claims    │─────────────────────▶│    OneLake     │              │
│  └──────────────┘                      └─────────────────┘              │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                      Intelligent Application                             │
│  ┌────────────────┐   ┌─────────────┐   ┌────────────┐                 │
│  │ Azure AI Search│   │ Azure OpenAI │   │Azure Redis │                 │
│  │  (Full-text)   │   │    (GPT-4)   │   │  (Cache)   │                 │
│  └───────┬────────┘   └──────┬──────┘   └─────┬──────┘                 │
│          │                   │                 │                         │
│          └───────────────────┼─────────────────┘                         │
│                              ▼                                           │
│                    ┌─────────────────┐                                   │
│                    │  Fraud Analysis │───▶  Analyst                     │
│                    │      Tool       │                                   │
│                    └─────────────────┘                                   │
└─────────────────────────────────────────────────────────────────────────┘
```

## ✨ Features

### 🔍 **Real-time Transaction Monitoring**
- Process and analyze transactions as they occur
- Support for payments, wire transfers, stock trades, and claims
- Automated risk scoring with configurable thresholds

### 🤖 **AI-Powered Analysis**
- Azure OpenAI integration for intelligent fraud detection
- Natural language chat interface for fraud investigation
- AI-generated recommendations and insights

### 📊 **Interactive Dashboard**
- Real-time fraud trends and statistics
- Risk distribution visualization
- Geographic analysis of transactions

### 🔔 **Alert Management**
- Priority-based alert queue
- AI-assisted alert investigation
- Resolution workflow with audit trail

### 👥 **Client Risk Profiles**
- Comprehensive client risk assessment
- Transaction history analysis
- AI-generated risk reports

### 🔎 **Full-text Search**
- Azure AI Search integration
- Semantic search capabilities
- Advanced filtering and faceting

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)
- Azure subscription (for cloud services)

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/fraud-detection.git
   cd fraud-detection
   ```

2. **Set up the backend**
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   
   pip install -r requirements.txt
   
   # Copy and configure environment
   copy env.example .env
   # Edit .env with your settings
   ```

3. **Initialize the database with sample data**
   ```bash
   python seed_data.py
   ```

4. **Start the backend**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Set up the frontend** (new terminal)
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

6. **Access the application**
   - Frontend: http://localhost:3000
   - API Docs: http://localhost:8000/docs

### Docker Deployment

```bash
# Build and run all services
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
```

### Kubernetes Deployment (AKS)

```bash
# Create namespace
kubectl apply -f kubernetes/namespace.yaml

# Create secrets (update with your values first)
kubectl apply -f kubernetes/secrets.yaml

# Deploy services
kubectl apply -f kubernetes/redis-deployment.yaml
kubectl apply -f kubernetes/backend-deployment.yaml
kubectl apply -f kubernetes/frontend-deployment.yaml
kubectl apply -f kubernetes/ingress.yaml
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | SQLite local |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL | - |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API key | - |
| `AZURE_OPENAI_DEPLOYMENT` | Model deployment name | gpt-4 |
| `AZURE_SEARCH_ENDPOINT` | Azure AI Search endpoint | - |
| `AZURE_SEARCH_API_KEY` | Azure AI Search key | - |
| `REDIS_URL` | Redis connection URL | localhost:6379 |
| `HIGH_RISK_THRESHOLD` | Risk score threshold for high risk | 0.8 |
| `MEDIUM_RISK_THRESHOLD` | Risk score threshold for medium risk | 0.5 |

### Azure Services Setup

1. **Azure SQL Database**
   - Create an Azure SQL Database
   - Update `DATABASE_URL` with connection string

2. **Azure OpenAI**
   - Create Azure OpenAI resource
   - Deploy GPT-4 model
   - Update endpoint and API key

3. **Azure AI Search**
   - Create Azure AI Search service
   - Create index for transactions
   - Update search endpoint and key

4. **Azure Cache for Redis**
   - Create Azure Cache for Redis
   - Update `REDIS_URL`

## 📁 Project Structure

```
frauddetection/
├── backend/
│   ├── app/
│   │   ├── models/          # SQLAlchemy models
│   │   ├── routers/         # FastAPI routes
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # Business logic
│   │   ├── config.py        # Configuration
│   │   ├── database.py      # Database setup
│   │   └── main.py          # FastAPI app
│   ├── Dockerfile
│   ├── requirements.txt
│   └── seed_data.py         # Sample data generator
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── api.js           # API client
│   │   └── App.jsx          # Root component
│   ├── Dockerfile
│   └── package.json
├── kubernetes/              # K8s manifests
├── docker-compose.yml
└── README.md
```

## 🔒 Security Considerations

- All API endpoints should be secured with authentication in production
- Use Azure Key Vault for secrets management
- Enable TLS/SSL for all communications
- Implement proper RBAC for analyst access
- Enable audit logging for compliance

## 📈 Scaling

The application is designed for horizontal scaling:

- **Backend API**: Stateless, scale with multiple replicas
- **Frontend**: Static assets served via CDN
- **Redis**: Use Azure Cache for Redis for clustering
- **Database**: Azure SQL with read replicas

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Azure AI Services for powering intelligent analysis
- Microsoft Fabric for data analytics
- The open-source community for the amazing tools

---

**Built with ❤️ for fraud analysts everywhere**

