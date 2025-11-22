# 🤖 Autonomous Multi-Chatbot Conversation Systems

Three Python systems where AI chatbots have autonomous conversations using the Anthropic Claude API. Each system offers different capabilities from basic conversations to news-driven discussions.

## 📦 Available Systems

### 1. **chatbot_system.py** - Basic System
Simple autonomous conversations with predefined topics and personalities.
- Fixed topic and bot personalities
- Round-robin conversation flow
- Easy to customize at the top of the file

### 2. **autonomous_multi_chatbot.py** - Advanced System
Fully autonomous with dynamic generation.
- **Random character generation** with unique traits
- **AI-powered topic generation** from categories
- **Natural conversation flow** (not round-robin)
- Intelligent speaker selection

### 3. **news_driven_chatbot.py** - News-Driven System
Real-time news discussions using Brave Search API.
- **Brave Search integration** for latest news
- **Article-based topics** from current events
- **News-aware characters** that reference article details
- 8 news categories (Technology, Politics, Science, etc.)

## 🌟 Key Features

- **Autonomous Conversations**: Bots discuss independently without intervention
- **Distinct Personalities**: Each bot has unique traits and perspectives
- **Contextual Responses**: Natural conversation flow with context awareness
- **JSON Logging**: Auto-saves all conversations with metadata
- **Clean Terminal Output**: Visual separators and thinking indicators

## 📋 Prerequisites

- Python 3.8+
- Anthropic API key ([get here](https://console.anthropic.com/))
- Brave API key ([get here](https://brave.com/search/api/)) - only for news_driven_chatbot.py

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd chat

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### 2. Set Up API Keys

Store your API keys in macOS Keychain, then update `.envrc`:

```bash
# Add keys to Keychain (one-time setup)
security add-generic-password -a "LOCAL" -s "CLAUDE_API_KEY" -w "sk-ant-api03-your-key-here"
security add-generic-password -a "LOCAL" -s "BRAVE_API_KEY" -w "your-brave-key-here"

# Load keys (already configured in .envrc)
source .envrc
```

Your `.envrc` retrieves keys from Keychain automatically.

### 3. Run a System

```bash
# Basic system with fixed topics
python chatbot_system.py

# Advanced system with dynamic generation
python autonomous_multi_chatbot.py

# News-driven discussions
python news_driven_chatbot.py
```

## ⚙️ System Comparison

| Feature | chatbot_system.py | autonomous_multi_chatbot.py | news_driven_chatbot.py |
|---------|------------------|----------------------------|----------------------|
| Topic Generation | Fixed/Manual | AI-Generated | News Article-Based |
| Character Creation | Predefined | Random/Dynamic | Random/Dynamic |
| Conversation Flow | Round-Robin | Natural Selection | Natural Selection |
| External APIs | Claude only | Claude only | Claude + Brave Search |
| Context Awareness | Basic | Advanced | News Article Context |
| Complexity | ⭐ Simple | ⭐⭐ Moderate | ⭐⭐⭐ Advanced |

## 🎨 Customization

### Basic System (chatbot_system.py)
Edit configuration at top of file:
```python
TOPIC = "Your custom topic"
NUM_BOTS = 4  # 2-6 bots
NUM_ROUNDS = 5
DELAY_BETWEEN_MESSAGES = 2.0
```

### Advanced System (autonomous_multi_chatbot.py)
Fully autonomous - just run it! Or customize:
```python
system.run_session(num_characters=3, num_turns=12)
```

### News-Driven System (news_driven_chatbot.py)
Specify category or let it choose randomly:
```python
from news_driven_chatbot import NewsCategory
system.run_session(category=NewsCategory.TECHNOLOGY)
```

## 📊 Example Output

```
🤖 AUTONOMOUS CHATBOT CONVERSATION
======================================================================
📌 TOPIC: The impact of AI on creative industries
👥 PARTICIPANTS: Alex, Sam, Jordan, Taylor
======================================================================

[Moderator]: Welcome! Today we're discussing: [topic]

💭 Alex is thinking...
[Alex]: I'm genuinely excited about how AI is democratizing creative tools...

💭 Sam is thinking...
[Sam]: Alex, I appreciate your optimism, but we need to consider the darker side...
```

## 💾 Output Files

Conversations are saved as JSON with timestamps:
- `conversation_YYYYMMDD_HHMMSS.json` (basic system)
- `autonomous_conversation_YYYYMMDD_HHMMSS.json` (advanced system)
- `news_conversation_YYYYMMDD_HHMMSS.json` (news-driven system)

JSON includes: topic, participants, full conversation, character profiles, and article data (for news system).

## 💰 Cost Estimates

Based on Claude Sonnet 4 pricing:
- **Basic/Advanced**: ~$0.01-0.02 per 5-10 round conversation
- **News-Driven**: ~$0.02-0.03 (includes topic generation from article)

## 🐛 Troubleshooting

### "ANTHROPIC_API_KEY not found!"
```bash
# Make sure you've sourced .envrc
source .envrc
```

### "BRAVE_API_KEY not found!" (news system only)
Get your key at https://brave.com/search/api/ and add to `.envrc`

### Import errors
```bash
# Activate virtual environment
source .venv/bin/activate
pip install -r requirements.txt
```

### Rate limiting
Increase delays in config or wait between runs.

## 🎯 Use Cases

- **Education**: Explore multiple perspectives on complex topics
- **Brainstorming**: Generate diverse ideas and viewpoints  
- **News Analysis**: Discuss current events with varied perspectives
- **Research**: Study multi-agent conversation patterns
- **Content Creation**: Generate dialogue for stories or scripts

## 📚 Architecture

```
chatbot_system.py (Basic)
├── ChatBot: Individual personas
└── ChatRoom: Conversation orchestration

autonomous_multi_chatbot.py (Advanced)
├── CharacterGenerator: Factory for random personas
├── TopicGenerator: AI-powered topic creation
└── ConversationOrchestrator: Natural conversation flow

news_driven_chatbot.py (News-Driven)
├── NewsSearchService: Brave API integration
├── ArticleSelector: Random article selection
├── NewsBasedTopicGenerator: Article-aware topics
├── CharacterGenerator: Random personas
└── NewsConversationOrchestrator: News-aware conversations
```

## 🔐 Security

- Never commit `.envrc` file (it's in `.gitignore`)
- Keep API keys secret
- Monitor API usage and costs
- Conversation logs contain no API keys

---

**Built with Claude Sonnet 4 - AI discussing AI about AI** 🤖💬

