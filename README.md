# Marcus AI Unified 🏛️

> **A production-ready AI system embodying the wisdom of Marcus Aurelius through advanced RAG (Retrieval-Augmented Generation) and personality-driven reasoning.**

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Production Ready](https://img.shields.io/badge/status-production--ready-green.svg)](https://github.com)

---

## 🎯 What is Marcus AI?

Marcus AI is an intelligent conversational system that channels the Stoic philosophy of Marcus Aurelius through:

- **🧠 Advanced RAG Pipeline**: Semantic search over authentic Stoic texts
- **🎭 Personality System**: Psychologically-modeled personality traits (Big Five)
- **🤖 Multi-Model Routing**: Intelligent selection between Claude and GPT-4
- **📊 Production Dashboard**: Event-sourced monitoring and analytics
- **⚡ Real-time Reasoning**: Context-aware philosophical guidance

### Key Features

✅ **Authentic Stoic Wisdom** - Responses grounded in Marcus Aurelius' Meditations  
✅ **Personality-Driven** - Consistent voice with psychological depth  
✅ **Production-Grade** - Event sourcing, ACID transactions, observability  
✅ **Scalable Architecture** - Clean separation of concerns, testable  
✅ **Developer-Friendly** - Comprehensive docs, examples, quick start  

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- OpenAI API key (for GPT-4)
- Anthropic API key (for Claude)

### Installation

```bash
# Clone repository
git clone <repository-url>
cd marcus-ai-unified

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp env.example .env
# Edit .env with your API keys
```

### Run the System

```bash
# Activate environment
source venv/bin/activate

# Option 1: Run Production Dashboard
streamlit run tools/production_dashboard/app.py
# Opens at http://localhost:8501

# Option 2: Quick Backend Demo
python examples/quick_backend_demo.py

# Option 3: Interactive Example
python examples/example.py

# Option 4: Run Core Engine Directly
python -c "from src.core.reasoning_engine import UnifiedReasoningEngine; engine = UnifiedReasoningEngine(); result = engine.ask('How should I handle stress?')"
```

**📖 For detailed instructions, see [QUICKSTART.md](QUICKSTART.md)**

---

## 📁 Project Structure

```
marcus-ai-unified/
├── src/                      # 📦 Source Code (main application)
│   ├── core/                # 💡 Core Business Logic
│   │   ├── reasoning_engine.py    # Main reasoning engine
│   │   ├── personality.py         # Personality system
│   │   ├── rag_system.py          # RAG system
│   │   ├── analytics_engine.py    # Analytics & insights
│   │   ├── integration_layer.py   # Component coordination
│   │   └── ml_model.py           # ML personalization
│   │
│   ├── api/                 # 🌐 API Layer (future expansion)
│   │   ├── routes/          # API endpoints
│   │   └── middleware/       # API middleware
│   │
│   ├── database/            # 🗄️ Database Layer
│   │   ├── astra_client.py       # DataStax Astra client
│   │   ├── profile_db.py         # User profile operations
│   │   ├── reflections_db.py     # Reflection management
│   │   └── notes_db.py           # Notes operations
│   │
│   ├── integrations/        # 🔌 External Integrations
│   │   ├── langflow_client.py    # LangFlow orchestration
│   │   ├── agent_router.py       # Multi-agent routing
│   │   ├── rag_pipeline.py       # RAG pipeline
│   │   └── stoic_prompts.py      # Stoic prompt templates
│   │
│   ├── models/              # 📋 Data Models
│   │   ├── profile.py            # User profile model
│   │   └── reflection.py         # Reflection model
│   │
│   └── utils/               # 🛠️ Utilities
│       ├── gamification.py       # Achievement system
│       └── session.py            # Session management
│
├── config/                  # ⚙️ Configuration
│   ├── settings.py              # Main application settings
│   ├── logging_config.py        # Logging configuration
│   ├── model_config.py          # AI model configurations
│   └── stoic_content.py         # Stoic philosophy content
│
├── tools/                   # 🔧 Development Tools
│   ├── production_dashboard/    # 📊 Production monitoring
│   └── etl_pipeline/            # ETL for knowledge processing
│
├── data/                    # 📚 Data Storage
│   ├── knowledge_base/          # Marcus Aurelius texts
│   ├── user_data/               # User-specific data
│   └── cache/                   # Cached data (ChromaDB, etc.)
│
├── tests/                   # 🧪 Test Suite
│   ├── unit/                    # Unit tests
│   ├── integration/             # Integration tests
│   └── fixtures/                # Test fixtures & mocks
│
├── scripts/                 # 📜 Utility Scripts
│   ├── setup.sh                 # Project setup
│   ├── quick_start.sh           # Quick start guide
│   ├── run_dashboard.sh         # Dashboard launcher
│   └── maintenance/             # Maintenance scripts
│
├── docs/                    # 📚 Documentation
│   ├── architecture/            # System architecture
│   ├── guides/                  # User & developer guides
│   └── reference/               # API reference
│
├── characters/              # 🎭 Character Definitions
│   └── marcus_aurelius.yaml     # Marcus's personality profile
│
├── examples/                # 💡 Code Examples
│   ├── example.py               # Basic usage
│   └── quick_backend_demo.py    # Backend demonstration
│
├── logs/                    # 📋 Application Logs
│   └── .gitkeep
│
└── notebooks/               # 📓 Jupyter Notebooks
    └── .gitkeep
```

---

## 🎓 Key Concepts

### RAG (Retrieval-Augmented Generation)

Marcus AI uses a sophisticated RAG pipeline:

1. **Query** → User asks a philosophical question
2. **Embed** → Convert to 384-dim vector (sentence-transformers)
3. **Search** → Find semantically similar passages (ChromaDB)
4. **Context** → Retrieve top-k relevant Stoic texts
5. **Generate** → LLM generates response grounded in retrieved context

### Personality System

The system models Marcus Aurelius using the Big Five personality traits:
- **Openness**: 85/100 (philosophical depth)
- **Conscientiousness**: 95/100 (discipline, virtue)
- **Extraversion**: 30/100 (introspective, reserved)
- **Agreeableness**: 70/100 (compassionate stoicism)
- **Neuroticism**: 20/100 (emotional stability)

These traits influence:
- Response tone and style
- Temperature adjustments
- Rhetorical strategies
- Reasoning emphasis

### Multi-Model Routing

Intelligent routing based on query type:
- **Claude** → Philosophical/abstract questions (meaning, virtue, wisdom)
- **GPT-4** → Practical/concrete questions (how-to, advice, specific situations)

---

## 📊 Production Dashboard

The system includes a **production-ready event-sourced dashboard**:

```bash
streamlit run tools/production_dashboard/app.py
```

**Features**:
- 🏠 **Overview**: Key metrics, model usage, recent activity
- 🔍 **Query Testing**: Live query execution with pipeline visualization
- 📊 **Metrics & Analytics**: P50/P95/P99 latency, success rates
- 🔧 **System Health**: Repository status, health checks
- 💾 **Data Management**: Export, import, backup
- 📈 **Event Explorer**: Browse raw event log

**Architecture**:
- **Event Sourcing**: All state changes as immutable events
- **SQLite WAL**: Concurrent reads + single writer
- **DuckDB/Parquet**: Fast columnar analytics
- **Stateless UI**: Restart-safe, rehydration from events

**📖 See [docs/architecture/PRODUCTION_DASHBOARD.md](docs/architecture/PRODUCTION_DASHBOARD.md) for details**

---

## 🛠️ Development

### Running Tests

```bash
# Activate environment
source venv/bin/activate

# Run all tests
python -m pytest tests/

# Run unit tests
python tests/unit/test_system.py

# Run integration tests
python tests/integration/test_app.py

# Run setup check
python tests/setup_check.py

# Run specific test categories
python -m pytest tests/unit/ -v
python -m pytest tests/integration/ -v
```

### ETL Pipeline

Process Marcus Aurelius texts for the knowledge base:

```bash
cd tools/etl_pipeline
./run_pipeline.sh
```

### Utility Scripts

Common maintenance and setup scripts:

```bash
# Quick project setup
./scripts/setup.sh

# Start development dashboard
./scripts/run_dashboard.sh

# Quick start guide
./scripts/quick_start.sh

# Maintenance scripts
./scripts/maintenance/organize_project.sh
./scripts/maintenance/cleanup_duplicates.sh
```

**Pipeline stages**:
1. **Collector** - Gather source texts
2. **Extractor** - Extract passages
3. **Cleaner** - Clean and normalize
4. **Structurer** - Structure into chunks
5. **Metadata** - Add themes, keywords
6. **Deduplicator** - Remove duplicates

---

## 📚 Documentation

### Getting Started
- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute quick start
- **[docs/guides/QUICKSTART.md](docs/guides/QUICKSTART.md)** - Detailed guide
- **[examples/](examples/)** - Code examples

### Architecture
- **[docs/architecture/ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md)** - System architecture
- **[docs/architecture/PRODUCTION_DASHBOARD.md](docs/architecture/PRODUCTION_DASHBOARD.md)** - Dashboard architecture
- **[CHANGELOG.md](CHANGELOG.md)** - Version history

### Guides
- **[docs/guides/PRODUCTION_SETUP.md](docs/guides/PRODUCTION_SETUP.md)** - Production deployment
- **[docs/guides/DEPLOYMENT_GUIDE.md](docs/guides/DEPLOYMENT_GUIDE.md)** - Deployment options

### Reference
- **[docs/reference/API_REFERENCE.md](docs/reference/API_REFERENCE.md)** - API documentation
- **[docs/reference/CONFIGURATION.md](docs/reference/CONFIGURATION.md)** - Configuration options

---

## 🏗️ Architecture Highlights

### Event Sourcing
```python
# Traditional: state lost on restart
state.query_count += 1  ❌

# Event sourcing: durable, auditable
event = DomainEvent.query_executed(...)
repository.save_event(event)  ✅
```

### Repository Pattern
```python
# Domain depends on interface
service = DashboardService(repository: EventRepository)

# Infrastructure provides implementation
repository = SQLiteEventRepository(db_path)  # or PostgresEventRepository
```

### CQRS (Command Query Responsibility Segregation)
```
Writes → SQLite (row-based, transactional)  → Fast inserts
Reads  → Parquet (columnar, partitioned)    → Fast analytics
```

---

## 🤝 Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

**Areas for contribution**:
1. Postgres support for event repository
2. Additional personality models (Seneca, Epictetus)
3. Multi-language support
4. Advanced analytics (anomaly detection)
5. Integration examples

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

**Technologies**:
- [Streamlit](https://streamlit.io/) - Dashboard framework
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [OpenAI](https://openai.com/) - GPT-4
- [Anthropic](https://www.anthropic.com/) - Claude
- [DuckDB](https://duckdb.org/) - Analytics engine
- [SQLite](https://sqlite.org/) - Event store

**Inspiration**:
- Marcus Aurelius - Meditations
- Stoic philosophy
- Event sourcing patterns
- Domain-driven design

---

## 🔗 Quick Links

- **Documentation**: [docs/](docs/)
- **Production Dashboard**: [tools/production_dashboard/](tools/production_dashboard/)
- **ETL Pipeline**: [tools/etl_pipeline/](tools/etl_pipeline/)
- **Examples**: [examples/](examples/)
- **Tests**: [tests/](tests/)
- **Scripts**: [scripts/](scripts/)
- **Core Engine**: [src/core/](src/core/)
- **Configuration**: [config/](config/)

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Email**: support@marcus-ai.example

---

**Built with ❤️ by the Marcus AI team**

*"You have power over your mind - not outside events. Realize this, and you will find strength."*  
— Marcus Aurelius, Meditations
