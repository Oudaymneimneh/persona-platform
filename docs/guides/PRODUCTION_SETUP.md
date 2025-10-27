# 🚀 Marcus Aurelius AI - Production Setup Guide

## 📋 Environment Variables Setup

Your `.env` file has been created! Now you need to configure it with your actual credentials.

### 1. Database Configuration (Astra DB)

#### Get Astra DB Credentials:
1. Go to [DataStax Astra](https://astra.datastax.com/)
2. Sign up/Login to your account
3. Create a new database:
   - **Database Name**: `marcus-aurelius-ai`
   - **Provider**: AWS (recommended)
   - **Region**: Choose closest to your users
   - **Keyspace**: `marcus_ai` (will be created automatically)

4. After creation, get your credentials:
   - **API Endpoint**: Copy the "API Endpoint" URL
   - **Token**: Generate a new token with "Database Administrator" role

#### Update your `.env` file:
```bash
# Edit the .env file
nano .env
```

Replace these values:
```env
ASTRA_DB_TOKEN=AstraCS:your_actual_token_here
ASTRA_DB_API_ENDPOINT=https://your-database-id-your-region.apps.astra.datastax.com
ASTRA_DB_NAMESPACE=marcus_ai
```

### 2. AI Configuration

#### OpenAI API Key:
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up/Login
3. Go to API Keys section
4. Create a new secret key
5. Copy the key (starts with `sk-`)

#### Anthropic API Key (Optional):
1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up/Login
3. Go to API Keys
4. Create a new key
5. Copy the key

#### Update your `.env` file:
```env
OPENAI_API_KEY=sk-your_actual_openai_key_here
ANTHROPIC_API_KEY=sk-ant-your_actual_anthropic_key_here
```

### 3. LangFlow Setup (Optional)

LangFlow provides advanced AI orchestration. You can run it locally or use the fallback AI.

#### Option A: Local LangFlow (Recommended for development)
```bash
# Install LangFlow
pip install langflow

# Run LangFlow
langflow run
```

#### Option B: Use Fallback AI (Simpler setup)
The application will automatically use OpenAI/Anthropic directly if LangFlow is not available.

## 🧪 Test Your Setup

### 1. Test Environment Variables
```bash
# Activate virtual environment
source venv/bin/activate

# Test configuration
python -c "
from config.settings import ASTRA_DB_TOKEN, OPENAI_API_KEY
print('✅ Environment variables loaded')
print(f'Astra DB Token: {ASTRA_DB_TOKEN[:20]}...' if ASTRA_DB_TOKEN else '❌ No Astra DB Token')
print(f'OpenAI Key: {OPENAI_API_KEY[:20]}...' if OPENAI_API_KEY else '❌ No OpenAI Key')
"
```

### 2. Test Database Connection
```bash
python -c "
from database.astra_client import AstraDBClient
try:
    client = AstraDBClient()
    if client.health_check():
        print('✅ Astra DB connection successful')
        stats = client.get_collection_stats()
        print(f'Collections: {stats}')
    else:
        print('❌ Astra DB connection failed')
except Exception as e:
    print(f'❌ Database error: {e}')
"
```

### 3. Test AI Components
```bash
python -c "
from ai.langflow_client import LangFlowClient, FallbackAI
from ai.rag_pipeline import RAGPipeline

# Test fallback AI
fallback = FallbackAI()
print(f'✅ Fallback AI available: {fallback.openai_available or fallback.anthropic_available}')

# Test RAG pipeline
try:
    rag = RAGPipeline()
    print('✅ RAG pipeline initialized')
except Exception as e:
    print(f'❌ RAG pipeline error: {e}')
"
```

### 4. Run the Application
```bash
# Start the application
streamlit run main.py
```

## 🚀 Production Deployment Options

### Option 1: Streamlit Cloud (Easiest)
1. Push your code to GitHub
2. Go to [Streamlit Cloud](https://share.streamlit.io/)
3. Connect your GitHub repository
4. Set environment variables in the Streamlit Cloud dashboard
5. Deploy!

### Option 2: Heroku
```bash
# Install Heroku CLI
# Create Procfile
echo "web: streamlit run main.py --server.port=\$PORT --server.address=0.0.0.0" > Procfile

# Create runtime.txt
echo "python-3.11.0" > runtime.txt

# Deploy
heroku create marcus-aurelius-ai
heroku config:set ASTRA_DB_TOKEN=your_token
heroku config:set OPENAI_API_KEY=your_key
git push heroku main
```

### Option 3: AWS/GCP/Azure
- Use containerized deployment with Docker
- Set up environment variables in your cloud platform
- Use managed databases for Astra DB
- Set up load balancing and auto-scaling

## 🔧 Troubleshooting

### Common Issues:

1. **Astra DB Connection Failed**
   - Check your token and endpoint
   - Ensure your IP is whitelisted
   - Verify the database is running

2. **OpenAI API Errors**
   - Check your API key
   - Verify you have credits/billing set up
   - Check rate limits

3. **Import Errors**
   - Ensure virtual environment is activated
   - Run `pip install -r requirements.txt`
   - Check Python version compatibility

4. **Streamlit Issues**
   - Clear browser cache
   - Check port availability
   - Restart the application

## 📊 Monitoring & Maintenance

### Health Checks
The application includes built-in health checks:
- Database connectivity
- AI service availability
- Component initialization

### Logging
- Application logs are written to console
- Database operations are logged
- AI requests are tracked

### Performance
- Vector search is optimized for Astra DB
- RAG pipeline uses efficient similarity search
- Fallback mechanisms ensure reliability

## 🎯 Next Steps After Setup

1. **Test the complete flow**:
   - Create a profile
   - Add some reflections
   - Chat with Marcus

2. **Customize content**:
   - Add more Stoic quotes
   - Customize virtue descriptions
   - Add more life challenges

3. **Scale up**:
   - Add more AI models
   - Implement user authentication
   - Add analytics and insights

## 🏛️ Ready for Wisdom!

Once configured, your Marcus Aurelius AI application will be ready to provide personalized Stoic wisdom to users worldwide!

---

**"The happiness of your life depends upon the quality of your thoughts." - Marcus Aurelius**


