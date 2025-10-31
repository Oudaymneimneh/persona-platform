# Manual Railway Deployment (No CLI Required)

## Step 1: Go to Railway

1. Visit [railway.app](https://railway.app)
2. Sign up/Login with GitHub
3. Click **"New Project"** → **"Deploy from GitHub repo"**

## Step 2: Connect Repository

1. Authorize Railway to access your GitHub
2. Select `persona-platform` repository
3. Click **"Deploy Now"**

Railway will auto-detect Python and install dependencies.

## Step 3: Configure Environment Variables

1. Click on your service → **"Variables"** tab
2. Click **"New Variable"**
3. Add these one by one (copy from your `.env` file):

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key
SEMANTIC_SIMILARITY_THRESHOLD=0.75
LLM_RELEVANCE_THRESHOLD=8.5
MIN_CONFIDENCE_SCORE=0.80
CHUNK_SIZE=512
CHUNK_OVERLAP=50
REQUIRE_ENTITY_MATCH=true
DEDUPLICATE=true
MIN_CHUNK_LENGTH=100
LOG_LEVEL=info
```

**If you have Anthropic key:**
```
ANTHROPIC_API_KEY=sk-ant-your-key
ENABLE_LLM_EXTRACTOR=true
```

## Step 4: Set Start Command

1. Go to **"Settings"** → **"Deploy"**
2. Under **"Start Command"**, set:
```
uvicorn src.api.graphql_app:app --host 0.0.0.0 --port $PORT
```

## Step 5: Deploy

1. Click **"Deploy"** or Railway will auto-deploy
2. Wait 3-5 minutes for build + model downloads
3. Click **"Settings"** → Copy the **domain** (e.g., `marcus-ai-xxx.up.railway.app`)

## Step 6: Test

Visit: `https://your-domain.up.railway.app/graphql`

You should see the GraphiQL playground!

---

**That's it!** No CLI needed. 🎉

