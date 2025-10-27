# ⚡ Quick Start Guide

Get Marcus Aurelius AI running in 5 minutes.

## Prerequisites

- Python 3.8 or higher
- At least ONE API key:
  - Claude API key (Anthropic) - **Recommended** for philosophical depth
  - OpenAI API key (GPT-4) - **Recommended** for practical advice

---

## Step 1: Setup (2 minutes)

```bash
cd /Users/build/marcus-ai-unified

# Run setup script
./setup.sh

# Activate virtual environment
source venv/bin/activate
```

---

## Step 2: Configure API Keys (1 minute)

```bash
# Edit .env file
nano .env

# Add at least ONE API key:
ANTHROPIC_API_KEY=sk-ant-xxxxx     # For Claude (philosophical depth)
OPENAI_API_KEY=sk-xxxxx            # For GPT-4 (practical advice)
```

**Get API keys:**
- Claude: https://console.anthropic.com/
- OpenAI: https://platform.openai.com/api-keys

**Recommended:** Configure both for best results with intelligent routing.

---

## Step 3: Test (1 minute)

```bash
# Run test suite
python3 test_system.py
```

Expected output (without ChromaDB):
```
✅ PASSED: Personality System
✅ PASSED: Knowledge Base
✅ PASSED: Engine Initialization
...
```

---

## Step 4: Use (1 minute)

### Interactive Python

```python
python3

>>> from core import UnifiedReasoningEngine
>>> engine = UnifiedReasoningEngine()
>>> result = engine.ask("How should I deal with anger?")
>>> print(result['response'])
```

### Script

Create `ask_marcus.py`:

```python
from core import UnifiedReasoningEngine

# Initialize
engine = UnifiedReasoningEngine()

# Ask questions
questions = [
    "What is virtue?",  # → Routes to Claude (philosophical)
    "How do I handle stress at work?",  # → Routes to GPT-4 (practical)
]

for question in questions:
    result = engine.ask(question)
    print(f"\nQ: {question}")
    print(f"Model: {result['model_used']}")
    print(f"A: {result['response']}\n")
```

Run it:

```bash
python3 ask_marcus.py
```

---

## Model Routing

The system intelligently routes questions:

| Question Type | Example | Routes To |
|--------------|---------|-----------|
| Philosophical | "What is the meaning of virtue?" | **Claude** (deep philosophy) |
| Practical | "How do I handle difficult coworkers?" | **GPT-4** (actionable advice) |
| General Stoic | "Tell me about Marcus Aurelius" | **Claude** (default) |

**You can force a specific model:**

```python
# Force Claude
result = engine.ask("Any question", model='claude')

# Force GPT-4
result = engine.ask("Any question", model='gpt-4')

# Auto-route (default)
result = engine.ask("Any question", model='auto')
```

---

## Common Issues

### "No LLM models available"

**Solution**: Add API keys to `.env`:

```bash
nano .env

# Add at least one:
ANTHROPIC_API_KEY=sk-ant-xxxxx
OPENAI_API_KEY=sk-xxxxx
```

### "Knowledge base not found"

**Solution**: Ensure data files exist:

```bash
ls data/final/semantic_chunks.json
# Should show file (~700KB)
```

If missing:
```bash
cp /Users/build/marcus-ai-projects/cognitive-brain/data/final/*.json data/final/
```

### "Character definition not found"

**Solution**: Ensure YAML exists:

```bash
ls characters/marcus_aurelius.yaml
# Should show file (~22KB)
```

If missing:
```bash
cp /Users/build/marcus-character-engine/characters/marcus_aurelius.yaml characters/
```

---

## What's Happening

When you ask a question:

1. **RAG Retrieval**: Searches 701 semantic chunks for relevant Marcus passages
2. **Personality Application**: Applies Marcus's Big Five traits, classical vocabulary
3. **Intelligent Routing**: 
   - Philosophical → Claude
   - Practical → GPT-4
   - Default → Claude (for Stoic wisdom)
4. **Prompt Building**: Combines personality + context into rich prompt
5. **Response Generation**: Selected LLM generates as Marcus
6. **Result**: Authentic Stoic wisdom with proper citations

---

## Next Steps

- Read `README.md` for detailed usage
- Read `ARCHITECTURE.md` to understand the system
- Customize `characters/marcus_aurelius.yaml` to adjust personality
- Add more chunks to `data/final/semantic_chunks.json` for more knowledge

---

**Ready! Marcus Aurelius awaits your questions.** 🏛️
