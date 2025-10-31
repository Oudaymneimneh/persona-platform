# Deployment Guide: Marcus AI + Replit Dashboard

Complete guide to deploying the full Marcus AI extraction pipeline with Supabase backend and Replit frontend.

## Architecture Overview

```
┌─────────────────┐     GraphQL      ┌──────────────────┐
│  Replit React   │ ◄──────────────► │  FastAPI Server  │
│   Dashboard     │   WebSocket      │   + Strawberry   │
└─────────────────┘                  └──────────────────┘
                                              │
                                              ▼
                                     ┌──────────────────┐
                                     │    Supabase      │
                                     │  (Postgres+RLS)  │
                                     └──────────────────┘
                                              │
                                              ▼
                                     ┌──────────────────┐
                                     │  Object Storage  │
                                     │   (documents)    │
                                     └──────────────────┘
```

## Prerequisites

- Python 3.9+
- Node.js 18+
- Supabase account
- Anthropic API key (optional, for LLM validation)

---

## Part 1: Supabase Setup

### 1.1 Create Project

1. Go to [supabase.com](https://supabase.com) → New Project
2. Choose region, set password
3. Wait for provisioning (~2 minutes)

### 1.2 Run Schema Migration

1. Open SQL Editor in Supabase dashboard
2. Copy contents of `database/supabase_schema.sql`
3. Execute the script
4. Verify tables created: `documents`, `jobs`, `chunks`, `metrics`, `brain_nodes`, `brain_edges`

### 1.3 Create Storage Buckets

1. Navigate to Storage → New Bucket
2. Create three buckets:
   - `documents` (private)
   - `exports` (private)
   - `models` (optional, private)
3. Set RLS policies for each bucket (user-scoped access)

### 1.4 Enable Realtime

1. Go to Database → Replication
2. Enable realtime for:
   - `jobs`
   - `metrics`
   - `chunks`

### 1.5 Get Credentials

Copy from Settings → API:
- Project URL: `https://xxxxx.supabase.co`
- `anon` key (public, safe for frontend)
- `service_role` key (private, backend only)

---

## Part 2: Backend Deployment

### 2.1 Install Dependencies

```bash
cd persona-platform
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
pip install fastapi uvicorn strawberry-graphql supabase-py
```

### 2.2 Download Models

```bash
# Sentence transformer (420MB)
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-mpnet-base-v2')"

# spaCy NER model (optional, 440MB)
python -m spacy download en_core_web_trf
```

### 2.3 Configure Environment

Copy `env.template` to `.env`:

```bash
cp env.template .env
```

Edit `.env`:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
ANTHROPIC_API_KEY=sk-ant-your-key  # optional

SEMANTIC_SIMILARITY_THRESHOLD=0.75
LLM_RELEVANCE_THRESHOLD=8.5
ENABLE_LLM_EXTRACTOR=false  # set true if you have Anthropic key
```

### 2.4 Test Locally

```bash
# Run FastAPI server
python src/api/graphql_app.py
```

Visit `http://localhost:8000/graphql` → GraphiQL playground should load.

Test query:

```graphql
query {
  dashboardMetrics(period: "24h") {
    activeModules
    systemHealth
    avgLatencyMs
  }
}
```

### 2.5 Deploy to Production

#### Option A: Railway

1. Install Railway CLI: `npm i -g @railway/cli`
2. Login: `railway login`
3. Initialize: `railway init`
4. Add environment variables:
   ```bash
   railway variables set SUPABASE_URL=...
   railway variables set SUPABASE_SERVICE_KEY=...
   ```
5. Deploy:
   ```bash
   railway up
   ```

#### Option B: Render

1. Create `render.yaml`:
   ```yaml
   services:
     - type: web
       name: marcus-ai-api
       env: python
       buildCommand: pip install -r requirements.txt && python -m spacy download en_core_web_trf
       startCommand: uvicorn src.api.graphql_app:app --host 0.0.0.0 --port $PORT
   ```
2. Connect repo to Render
3. Add environment variables in dashboard
4. Deploy

#### Option C: Replit (same host as frontend)

1. Add `.replit` config:
   ```toml
   run = "uvicorn src.api.graphql_app:app --host 0.0.0.0 --port 8000"
   [nix]
   channel = "stable-23_05"
   [env]
   PYTHONPATH = "/home/runner/${REPL_SLUG}"
   ```
2. Add `replit.nix`:
   ```nix
   { pkgs }: {
     deps = [
       pkgs.python39Full
       pkgs.python39Packages.pip
     ];
   }
   ```
3. Install dependencies in Shell tab
4. Run

---

## Part 3: Frontend Setup (Replit)

### 3.1 Copy Client Files

Copy these files to your Replit project:

- `replit-client/apolloClient.ts` → `lib/apolloClient.ts`
- `replit-client/hooks/useDashboard.ts` → `hooks/useDashboard.ts`
- `graphql/schema.graphql` → `graphql/schema.graphql` (for codegen)

### 3.2 Install Dependencies

In Replit Shell:

```bash
npm install @apollo/client graphql graphql-ws
```

### 3.3 Configure Environment

Add Secrets in Replit:

- `NEXT_PUBLIC_GRAPHQL_URL` = `https://your-backend.railway.app/graphql`
- `NEXT_PUBLIC_GRAPHQL_WS_URL` = `wss://your-backend.railway.app/graphql`
- `NEXT_PUBLIC_API_KEY` = (generate a secure token)

### 3.4 Wrap App with Apollo Provider

Edit `_app.tsx`:

```tsx
import { ApolloProvider } from '@apollo/client';
import apolloClient from '../lib/apolloClient';

function MyApp({ Component, pageProps }) {
  return (
    <ApolloProvider client={apolloClient}>
      <Component {...pageProps} />
    </ApolloProvider>
  );
}

export default MyApp;
```

### 3.5 Wire Dashboard Components

Example for the metrics cards:

```tsx
// pages/index.tsx
import { useDashboardMetrics } from '../hooks/useDashboard';

export default function Dashboard() {
  const { data, loading, error } = useDashboardMetrics('24h');
  
  if (loading) return <Spinner />;
  if (error) return <ErrorAlert message={error.message} />;
  
  const metrics = data?.dashboardMetrics;
  
  return (
    <div>
      <MetricCard 
        title="Active Modules"
        value={metrics.activeModules}
        change={metrics.activeModulesChange}
      />
      <MetricCard 
        title="System Health"
        value={`${metrics.systemHealth}%`}
        change={metrics.systemHealthChange}
      />
      {/* ... more cards */}
    </div>
  );
}
```

### 3.6 Brain Map Visualization

```tsx
// components/BrainMap.tsx
import { useBrainMap } from '../hooks/useDashboard';
import ForceGraph from 'react-force-graph-2d';

export function BrainMap({ jobId }) {
  const { data } = useBrainMap(jobId);
  
  if (!data) return <Skeleton />;
  
  const graphData = {
    nodes: data.brainMap.nodes.map(n => ({ id: n.id, label: n.label, type: n.nodeType })),
    links: data.brainMap.edges.map(e => ({ source: e.sourceNodeId, target: e.targetNodeId }))
  };
  
  return <ForceGraph graphData={graphData} />;
}
```

---

## Part 4: Testing End-to-End

### 4.1 Upload a Test Document

```graphql
mutation {
  createDocument(input: {
    title: "Test Marcus Passage"
    sourceType: TEXT
    content: "Marcus Aurelius was a Roman emperor and Stoic philosopher..."
  }) {
    id
    title
  }
}
```

### 4.2 Run Pipeline

```graphql
mutation {
  runPipeline(input: {
    documentId: "uuid-from-step-4.1"
    config: {
      semanticSimilarityThreshold: 0.75
      chunkSize: 512
    }
  }) {
    id
    status
    progressPercent
  }
}
```

### 4.3 Subscribe to Updates

```graphql
subscription {
  jobUpdated(jobId: "uuid-from-step-4.2") {
    status
    stage
    progressPercent
  }
}
```

### 4.4 View Results

```graphql
query {
  chunks(filter: { jobId: "uuid-from-step-4.2", minScore: 0.7 }) {
    id
    text
    finalScore
    extractorType
  }
}
```

---

## Part 5: Production Checklist

### Security

- [ ] Rotate Supabase `service_role` key if exposed
- [ ] Enable RLS on all tables
- [ ] Set CORS origins to production domains only
- [ ] Use HTTPS for all endpoints
- [ ] Implement rate limiting on GraphQL

### Performance

- [ ] Enable Redis caching for embeddings
- [ ] Configure CDN for static assets
- [ ] Set up connection pooling for Postgres
- [ ] Monitor query performance with Supabase dashboard

### Monitoring

- [ ] Add Sentry for error tracking
- [ ] Set up Prometheus metrics
- [ ] Configure log aggregation (Datadog, Logtail)
- [ ] Create alerts for failed jobs

### Scaling

- [ ] Use background task queue (Celery, BullMQ) for long jobs
- [ ] Implement horizontal scaling for API workers
- [ ] Add read replicas for Supabase if needed
- [ ] Cache GraphQL queries with persisted queries

---

## Troubleshooting

### Models Not Loading

```bash
# Pre-download models in Docker build
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-mpnet-base-v2')"
```

### CORS Errors

Check `CORS_ORIGINS` includes your Replit domain:

```env
CORS_ORIGINS=https://your-repl.replit.app,https://*.replit.dev
```

### Subscription Not Working

Ensure WebSocket URL uses `wss://` (not `ws://`) for HTTPS deployments.

### Slow First Request

Models load lazily. Add warmup endpoint:

```python
@app.on_event("startup")
async def warmup():
    semantic_extractor._embed_text("warmup")
```

---

## Next Steps

1. **Add authentication**: Integrate Supabase Auth with JWT validation
2. **Batch processing**: Queue system for large document sets
3. **Export formats**: CSV, JSON, PDF generation
4. **Analytics**: Track extraction quality over time
5. **Custom models**: Fine-tune sentence transformer on domain data

---

## Support

- GitHub Issues: `persona-platform/issues`
- Documentation: `docs/`
- API Reference: `https://your-backend/graphql` (introspection enabled)

---

**Deployment complete!** 🎉

Visit your Replit dashboard to see real-time extraction metrics.

