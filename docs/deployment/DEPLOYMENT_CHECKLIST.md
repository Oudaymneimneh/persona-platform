# Deployment Checklist

Follow these steps in order to deploy the full Marcus AI system with Replit dashboard.

## Prerequisites

- [ ] Python 3.9+ installed
- [ ] Node.js 18+ installed
- [ ] Git repository cloned
- [ ] Supabase account created
- [ ] Railway account created (or Render/Replit)
- [ ] Anthropic API key (optional, for LLM validation)

---

## Phase 1: Supabase Setup

- [ ] Run `./scripts/setup_supabase.sh`
- [ ] Create Supabase project
- [ ] Apply database schema from `database/supabase_schema.sql`
- [ ] Create storage buckets: `documents`, `exports`, `models`
- [ ] Enable realtime on `jobs`, `metrics`, `chunks`
- [ ] Save credentials to `.env`

**Validation:**
```bash
cat .env | grep SUPABASE_URL
```

---

## Phase 2: Backend Deployment

- [ ] Install Python dependencies: `pip install -r requirements.txt`
- [ ] Download models:
  ```bash
  python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-mpnet-base-v2')"
  python -m spacy download en_core_web_trf  # optional
  ```
- [ ] Test locally:
  ```bash
  python src/api/graphql_app.py
  # Visit http://localhost:8000/graphql
  ```
- [ ] Deploy to Railway: `./scripts/deploy_backend.sh`
- [ ] Save deployment URL

**Validation:**
```bash
curl https://your-backend.railway.app/health
```

---

## Phase 3: Frontend Wiring

- [ ] Copy files to Replit:
  ```
  replit-client/lib/ → lib/
  replit-client/hooks/ → hooks/
  replit-client/components/ → components/
  replit-client/pages/ → pages/
  replit-client/styles/ → styles/
  ```
- [ ] Install dependencies in Replit:
  ```bash
  npm install @apollo/client graphql graphql-ws
  npm install -D tailwindcss postcss autoprefixer
  ```
- [ ] Add Secrets in Replit:
  ```
  NEXT_PUBLIC_GRAPHQL_URL=https://your-backend.railway.app/graphql
  NEXT_PUBLIC_GRAPHQL_WS_URL=wss://your-backend.railway.app/graphql
  NEXT_PUBLIC_API_KEY=<generate-random-key>
  ```
- [ ] Configure Tailwind: `npx tailwindcss init -p`
- [ ] Start dev server: `npm run dev`

**Validation:**
- Dashboard loads without errors
- Metric cards display values
- No console errors

---

## Phase 4: End-to-End Testing

- [ ] Run integration test:
  ```bash
  python scripts/test_integration.py
  ```
- [ ] Expected output:
  - ✓ Connected to Supabase
  - ✓ Document created
  - ✓ Job created
  - ✓ Pipeline completed
  - ✓ Chunks in database: 5-10
  - ✓ GraphQL query successful

- [ ] Test in Replit dashboard:
  - Open dashboard URL
  - Check "Active Modules" shows 6
  - Check "System Health" shows ~100%
  - Check "Recent Jobs" lists the test job
  - Verify metrics update (refresh page)

---

## Phase 5: Production Readiness

### Security
- [ ] Rotate Supabase service key if exposed
- [ ] Enable RLS policies on all tables (already in schema)
- [ ] Set `CORS_ORIGINS` to production domains only
- [ ] Use HTTPS for all endpoints
- [ ] Add rate limiting (Railway provides this)

### Performance
- [ ] Pre-build models in Docker image
- [ ] Enable connection pooling (Supabase handles this)
- [ ] Configure CDN for frontend assets
- [ ] Add Redis caching (optional)

### Monitoring
- [ ] Add Sentry DSN to `.env`
- [ ] Configure log aggregation
- [ ] Set up uptime monitoring (UptimeRobot, Better Uptime)
- [ ] Create alerts for failed jobs

### Documentation
- [ ] Update README with your deployment URLs
- [ ] Document API endpoints
- [ ] Add troubleshooting guide
- [ ] Record demo video

---

## Verification Matrix

| Component | Status | URL | Test |
|-----------|--------|-----|------|
| Supabase DB | [ ] | https://supabase.com/dashboard | Run SQL: `SELECT count(*) FROM jobs` |
| Backend API | [ ] | https://your-backend/graphql | Open GraphiQL playground |
| Frontend | [ ] | https://your-repl.replit.app | Dashboard loads |
| WebSocket | [ ] | wss://your-backend/graphql | Check browser DevTools Network tab |
| Storage | [ ] | Supabase Storage | Upload test file |

---

## Rollback Plan

If deployment fails:

1. **Backend issues:**
   ```bash
   railway rollback
   # Or redeploy last working version
   ```

2. **Frontend issues:**
   - Revert commits in Replit
   - Clear browser cache
   - Check Secrets are set correctly

3. **Database issues:**
   - Restore from Supabase backup
   - Re-run schema: `database/supabase_schema.sql`

---

## Post-Deployment

- [ ] Monitor logs for first 24 hours
- [ ] Test with real documents (not just sample text)
- [ ] Measure latency and optimize if needed
- [ ] Gather user feedback
- [ ] Plan Phase 4 features (LLM validation, batch uploads, etc.)

---

## Support

- **Issues:** Check `docs/DEPLOYMENT_GUIDE.md`
- **Logs:** Railway dashboard or `railway logs`
- **Database:** Supabase dashboard → SQL Editor
- **Frontend:** Replit Shell → `npm run dev` logs

---

**Estimated time to complete:** 60-90 minutes

**Status:** Ready for deployment ✓

