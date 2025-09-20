# Technical Architecture Plan: OMEGA Platform

**Plan ID**: `001-omega-architecture`
**Created**: 2025-09-19
**Status**: Draft
**Based on Spec**: omega-platform.md

## Architecture Overview

OMEGA follows a microservices architecture deployed via Docker Swarm on a private VPS, emphasizing modularity, scalability, and cost-effectiveness for a bootstrapped human development platform.

```
┌─────────────────────────────────────────────────────────────────┐
│                         Internet                                │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                  Nginx Reverse Proxy                           │
│                 (SSL Termination)                              │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│                   Omega API Gateway                            │
│              (FastAPI + Pydantic-AI)                           │
│  Routes: /assess, /chat, /mcp, /metrics, /health              │
└─────┬─────────────────┬─────────────────┬─────────────────┬─────┘
      │                 │                 │                 │
      ▼                 ▼                 ▼                 ▼
┌─────────┐    ┌─────────────┐    ┌───────────┐    ┌─────────────┐
│  NATS   │    │  ChromaDB   │    │ Supabase  │    │   Airflow   │
│Message  │    │  Vector     │    │ Database  │    │   Data      │
│  Bus    │    │ Database    │    │  (Ext.)   │    │ Pipeline    │
└─────────┘    └─────────────┘    └───────────┘    └─────────────┘
      │
      ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MCP Agents Hub                               │
│    Flow-Coach | Shadow-Guide | Grit-Trainer                    │
└─────────────────────────────────────────────────────────────────┘
      │
      ▼
┌─────────────────────────────────────────────────────────────────┐
│              External Services                                  │
│         OpenRouter (Kimi K2) | Monitoring Stack                │
└─────────────────────────────────────────────────────────────────┘
```

## Service Architecture

### 1. API Gateway Service (omega-api)

**Technology Stack:**
- FastAPI (Python 3.11+)
- Pydantic-AI for LLM orchestration
- Python libraries: httpx, python-dotenv, openai

**Responsibilities:**
- Route incoming requests to appropriate handlers
- Implement authentication and authorization
- Coordinate with specialized agents via NATS
- Handle real-time coaching conversations
- Serve assessment endpoints

**Endpoints:**
```
POST /api/v1/assess
  - Input: Assessment data (Flow/Integral/GRIT)
  - Process: Validate → Store → Score → Return insights
  - Output: Immediate feedback + trend analysis

POST /api/v1/chat
  - Input: User message + context
  - Process: Agent selection → Conversation management
  - Output: Streaming coaching response

POST /api/v1/mcp
  - Input: MCP protocol message
  - Process: Validate JWT → NATS publish → Await response
  - Output: MCP-compliant response

GET /api/v1/metrics
  - Output: Prometheus metrics for monitoring

GET /api/v1/health
  - Output: Service health status
```

**Configuration:**
```python
# Environment Variables
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=moonshotai/kimi-k2
NATS_URL=nats://nats:4222
SUPABASE_URL=${SUPABASE_URL}
SUPABASE_KEY=${SUPABASE_SERVICE_ROLE}
VECTORDB_URL=http://chroma:8000
```

### 2. Message Bus (NATS)

**Purpose:** Enable asynchronous communication between services
**Image:** `nats:2.10-alpine`
**Configuration:**
- Persistent storage for message durability
- JetStream for guaranteed delivery
- Subject-based routing for agent communication

**Message Patterns:**
```
Subjects:
  mcp.request.{agent_type}    # Route to specific agent
  mcp.response.{session_id}   # Return responses
  assess.process.{user_id}    # Assessment processing
  analytics.update.{metric}   # Analytics updates
```

### 3. Vector Database (ChromaDB)

**Purpose:** Semantic search and conversation memory
**Image:** `chromadb/chroma:latest`
**Features:**
- Embedding storage for coaching resources
- Conversation history clustering
- Semantic search for personalized recommendations
- User journey pattern analysis

**Collections:**
```
coaching_resources:
  - Flow state optimization techniques
  - Integral development exercises
  - GRIT building strategies

user_conversations:
  - Anonymized conversation embeddings
  - Context clustering for pattern recognition
  - Personalized coaching path recommendations

assessment_insights:
  - Cross-framework correlation patterns
  - Optimal intervention timing data
```

### 4. Data Pipeline (Airflow)

**Purpose:** ETL processes and analytics computation
**Image:** Custom build based on `apache/airflow:latest`
**Executor:** LocalExecutor (single VPS deployment)

**DAGs:**
```python
01_ingest_assessment:
  - Schedule: Real-time trigger
  - Process: New assessment → Validation → Supabase → ChromaDB embedding

02_ingest_hrv_wearable:
  - Schedule: Daily
  - Process: Wearable data → Correlation analysis → Flow prediction

03_embed_journals_chroma:
  - Schedule: Hourly
  - Process: New journal entries → Embedding → Semantic indexing

04_cluster_emotions:
  - Schedule: Daily
  - Process: Conversation analysis → Emotion clustering → Insights

04b_supabase_prune:
  - Schedule: Daily
  - Process: Archive data >7 days → Maintain free tier limits

05_eval_agents_kimi_k2:
  - Schedule: Weekly
  - Process: Agent performance evaluation → Model fine-tuning

06_pymc_drift_alerts:
  - Schedule: Hourly
  - Process: User pattern analysis → Anomaly detection → Coaching alerts
```

### 5. Frontend Dashboard (Streamlit)

**Purpose:** User interface for assessments and coaching
**Technology:** Streamlit with custom components
**Features:**
- Interactive assessment forms
- Real-time coaching chat interface
- Progress visualization dashboards
- Coach administration panels

**Pages:**
```
/dashboard          # Main user dashboard
/assess/flow        # Flow daily check-in
/assess/integral    # Integral radar assessment
/assess/grit        # GRIT evaluation
/chat              # Coaching conversation interface
/progress          # Development analytics
/admin             # Coach administration (role-based)
```

### 6. Monitoring Stack

**Prometheus Configuration:**
```yaml
scrape_configs:
  - job_name: 'omega-api'
    static_configs:
      - targets: ['omega-api:8000']
  - job_name: 'nats'
    static_configs:
      - targets: ['nats:8222']
  - job_name: 'chroma'
    static_configs:
      - targets: ['chroma:8000']
```

**Grafana Dashboards:**
- System Performance (CPU, Memory, Disk)
- API Performance (Response times, Error rates)
- User Engagement (Assessment completion, Chat activity)
- Business Metrics (Development progress, Coaching effectiveness)

## Data Architecture

### Database Schema (Supabase)

```sql
-- Users and Authentication
CREATE TABLE auth.users (
  id UUID PRIMARY KEY,
  email VARCHAR UNIQUE,
  created_at TIMESTAMP,
  metadata JSONB
);

-- Flow Assessments
CREATE TABLE flow_assessments (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES auth.users(id),
  assessment_date DATE,
  struggle INTEGER CHECK (struggle BETWEEN 1 AND 5),
  release INTEGER CHECK (release BETWEEN 1 AND 5),
  flow INTEGER CHECK (flow BETWEEN 1 AND 5),
  recovery INTEGER CHECK (recovery BETWEEN 1 AND 5),
  triggers JSONB,
  blockers JSONB,
  context_tags TEXT[],
  notes TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Integral Assessments
CREATE TABLE integral_assessments (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES auth.users(id),
  assessment_date DATE,
  wake_up INTEGER CHECK (wake_up BETWEEN 1 AND 10),
  grow_up INTEGER CHECK (grow_up BETWEEN 1 AND 10),
  clean_up INTEGER CHECK (clean_up BETWEEN 1 AND 10),
  open_up INTEGER CHECK (open_up BETWEEN 1 AND 10),
  show_up INTEGER CHECK (show_up BETWEEN 1 AND 10),
  development_goals TEXT[],
  created_at TIMESTAMP DEFAULT NOW()
);

-- GRIT Assessments
CREATE TABLE grit_assessments (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES auth.users(id),
  assessment_date DATE,
  physical INTEGER CHECK (physical BETWEEN 1 AND 10),
  mental INTEGER CHECK (mental BETWEEN 1 AND 10),
  weaknesses INTEGER CHECK (weaknesses BETWEEN 1 AND 10),
  presence INTEGER CHECK (presence BETWEEN 1 AND 10),
  situation_context TEXT,
  improvement_actions TEXT[],
  created_at TIMESTAMP DEFAULT NOW()
);

-- Coaching Sessions
CREATE TABLE coaching_sessions (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES auth.users(id),
  agent_type VARCHAR, -- 'flow-coach', 'shadow-guide', 'grit-trainer'
  session_start TIMESTAMP,
  session_end TIMESTAMP,
  message_count INTEGER,
  satisfaction_rating INTEGER CHECK (satisfaction_rating BETWEEN 1 AND 5),
  effectiveness_score DECIMAL,
  session_metadata JSONB,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_flow_user_date ON flow_assessments(user_id, assessment_date);
CREATE INDEX idx_integral_user_date ON integral_assessments(user_id, assessment_date);
CREATE INDEX idx_grit_user_date ON grit_assessments(user_id, assessment_date);
CREATE INDEX idx_coaching_user_date ON coaching_sessions(user_id, session_start);
```

### Data Retention Strategy

**7-Day Rolling Window (Free Tier Optimization):**
- Archive assessments >7 days to compressed JSON in object storage
- Maintain aggregated analytics in summary tables
- Real-time coaching uses recent data + cached insights

## Security Architecture

### Authentication & Authorization
```python
# JWT-based authentication with Supabase
class AuthMiddleware:
    def verify_token(self, token: str) -> User:
        # Verify with Supabase auth service
        # Extract user roles and permissions
        # Cache for performance

    def require_role(self, role: str):
        # Decorator for role-based access control
```

### Data Protection
- End-to-end encryption for sensitive coaching data
- Field-level encryption for assessment responses
- Anonymization for analytics and research
- GDPR-compliant data export/deletion

### Network Security
```yaml
# Docker network isolation
networks:
  omega-net:
    driver: overlay
    encrypted: true
    attachable: false

# Service communication over encrypted channels
# Nginx SSL termination with Let's Encrypt
# VPS firewall configuration (UFW)
```

## Deployment Architecture

### VPS Requirements
```yaml
minimum_specs:
  ram: 4GB
  cpu: 2vCPU
  storage: 50GB SSD
  os: Ubuntu 22.04 LTS
  network: 1Gbps

docker_swarm:
  mode: single-node  # Initially, scale to multi-node later
  overlay_networks: enabled
  secrets_management: enabled
```

### Docker Stack Configuration
```yaml
# docker-compose.yml (production)
version: '3.8'
services:
  omega-api:
    image: omega/api:latest
    deploy:
      replicas: 2
      resources:
        limits:
          memory: 512M
        reservations:
          memory: 256M
    environment:
      - ENVIRONMENT=production
    secrets:
      - openrouter_api_key
      - supabase_service_role
    networks:
      - omega-net

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ssl-certs:/etc/nginx/ssl:ro
    deploy:
      placement:
        constraints:
          - node.role == manager
```

### CI/CD Pipeline
```yaml
# .github/workflows/deploy.yml
name: Deploy to VPS
on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run tests
        run: |
          docker-compose -f docker-compose.test.yml up --abort-on-container-exit

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to VPS
        run: |
          ssh ${{ secrets.VPS_USER }}@${{ secrets.VPS_HOST }} << 'EOF'
          cd /opt/omega
          git pull origin main
          docker stack deploy --compose-file docker-compose.yml omega-platform
          EOF
```

## Performance Specifications

### Response Time Targets
```
API Endpoints:
  /health: < 50ms p95
  /assess: < 500ms p95
  /chat: < 2s p95 (first token)
  /mcp: < 1s p95

Database Queries:
  Assessment retrieval: < 100ms p95
  Analytics aggregation: < 500ms p95
  Vector similarity search: < 200ms p95

LLM Integration:
  Kimi K2 response time: < 3s p95
  Token optimization: < 1000 tokens/conversation avg
```

### Scalability Targets
```
Concurrent Users: 1000
Daily Active Users: 5000
Assessments per day: 10000
Coaching conversations: 2000/day
Data growth: 1GB/month
```

## Cost Architecture

### Infrastructure Costs (Monthly)
```
VPS Hosting: $20-40
Supabase Free Tier: $0 (with 7-day retention)
ChromaDB Self-hosted: $0
OpenRouter/Kimi K2: $50-200 (usage-based)
Domain + SSL: $1
Monitoring (self-hosted): $0
Total: $71-241/month
```

### Cost Optimization Strategies
- Aggressive caching for LLM responses
- Batch processing for non-real-time analytics
- Compressed data storage for historical data
- Progressive feature rollout based on usage

## Risk Mitigation

### Technical Risks
1. **Single VPS Failure**: Automated backups + rapid redeployment
2. **Database Corruption**: Continuous WAL streaming + point-in-time recovery
3. **LLM API Outage**: Local fallback models + graceful degradation
4. **Network Partition**: Circuit breakers + retry logic

### Operational Risks
1. **Cost Overrun**: Usage alerting + automatic throttling
2. **Data Loss**: Encrypted off-site backups + recovery testing
3. **Security Breach**: Intrusion detection + incident response plan
4. **Performance Degradation**: Proactive monitoring + auto-scaling

## Future Architecture Considerations

### Phase 2 Enhancements
- Multi-region deployment for global availability
- Kubernetes migration for advanced orchestration
- Dedicated ML infrastructure for custom models
- Real-time collaboration features

### Integration Roadmap
- Mobile SDKs for native applications
- Webhook system for third-party integrations
- GraphQL API for flexible client queries
- Advanced analytics with machine learning pipelines

---

## Implementation Phases

### Phase 1: Core Infrastructure (Weeks 1-2)
- VPS setup and Docker Swarm initialization
- Basic API gateway with authentication
- Supabase integration and schema creation
- Essential monitoring setup

### Phase 2: Assessment Engine (Weeks 3-4)
- Flow, Integral, and GRIT assessment endpoints
- Data validation and storage
- Basic analytics and trending

### Phase 3: Coaching System (Weeks 5-6)
- NATS message bus integration
- Agent orchestration system
- Kimi K2 LLM integration
- Basic conversation management

### Phase 4: Advanced Features (Weeks 7-8)
- ChromaDB vector search
- Airflow data pipelines
- Advanced monitoring and alerting
- Performance optimization

**Status**: Ready for task breakdown and implementation