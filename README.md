# 🤖 Autonomous Multi-Chatbot Conversation System

A Python system where multiple AI chatbots have autonomous conversations with each other about topics you specify. Built with the Anthropic Claude API, this system creates engaging multi-perspective discussions without user intervention once started.

## 🌟 Features

- **Autonomous Conversations**: Multiple AI bots discuss topics independently
- **Distinct Personalities**: Each bot has a unique perspective and communication style
- **Contextual Responses**: Bots build on previous messages naturally
- **Easy Configuration**: Simple settings at the top of the file
- **Conversation Logging**: Auto-saves all conversations to timestamped JSON files
- **Clean Output**: Beautiful terminal display with visual separators
- **Cost-Effective**: ~$0.01-0.02 per conversation

## 📋 Prerequisites

- Python 3.8 or higher
- Anthropic API key ([get one here](https://console.anthropic.com/))
- Basic familiarity with terminal/command line

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Clone or download this repository
cd chat

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### 2. Set Up API Key

```bash
# Edit .envrc and add your Anthropic API key
nano .envrc
```

Your `.envrc` file should look like:
```
export ANTHROPIC_API_KEY=sk-ant-api03-your-actual-key-here
```

**Load the environment variables:**
```bash
source .envrc
```

### 3. Run the System

```bash
python chatbot_system.py
```

That's it! The bots will start discussing the default topic.

## 🎨 How to Get an Anthropic API Key

1. Go to [console.anthropic.com](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Click "Create Key"
5. Copy the key (starts with `sk-ant-api03-`)
6. Paste it into your `.envrc` file with `export` prefix

**Note**: Keep your API key secret! Never commit the `.envrc` file to version control.

## ⚙️ Customization

### Change the Discussion Topic

Open `chatbot_system.py` and edit the configuration at the top:

```python
# CONFIGURATION - Edit these values to customize your conversation!

TOPIC = "Your custom topic here"  # Change this!
NUM_BOTS = 4  # Use 2-6 bots
NUM_ROUNDS = 5  # Number of conversation rounds
DELAY_BETWEEN_MESSAGES = 2.0  # Seconds between messages
```

### Example Topics

- "The future of remote work and digital nomadism"
- "Ethical considerations in genetic engineering"
- "The role of cryptocurrency in the global economy"
- "Climate change solutions for the next decade"
- "The impact of social media on mental health"
- "Space exploration: Mars colonization priorities"

### Available Bot Personalities

The system includes 6 pre-configured personalities:

1. **Alex** - Optimistic tech enthusiast (excited about possibilities)
2. **Sam** - Critical skeptic (questions assumptions)
3. **Jordan** - Practical professional (focuses on real-world applications)
4. **Taylor** - Creative artist (values human expression)
5. **Morgan** - Data-driven analyst (wants evidence and numbers)
6. **Riley** - Empathetic advocate (considers human impact)

### Adjust Number of Participants

```python
NUM_BOTS = 3  # Use 2-6 bots (system selects first N personalities)
```

### Change Conversation Length

```python
NUM_ROUNDS = 10  # More rounds = longer conversation
```

## 📊 Example Output

```
🚀 Starting Autonomous Multi-Chatbot System...

⚙️  Setting up chat room...
✓ Added Alex to the chat room
✓ Added Sam to the chat room
✓ Added Jordan to the chat room
✓ Added Taylor to the chat room

======================================================================
🤖 AUTONOMOUS CHATBOT CONVERSATION
======================================================================
📌 TOPIC: The impact of AI on creative industries
👥 PARTICIPANTS: Alex, Sam, Jordan, Taylor
======================================================================

[Moderator]: Welcome! Today we're discussing: The impact of AI on creative industries

--- Round 1 ---

💭 Alex is thinking...
[Alex]: I'm genuinely excited about how AI is democratizing creative tools! 
We're seeing artists without formal training produce stunning work using AI 
assistance. This technology isn't replacing creativity—it's amplifying it 
and making creative expression accessible to everyone.

💭 Sam is thinking...
[Sam]: Alex, I appreciate your optimism, but we need to consider the darker 
side. What about artists whose work was used to train these models without 
consent or compensation? We're essentially automating away creative jobs while 
building on the unpaid labor of existing creators. That's a serious ethical problem.

💭 Jordan is thinking...
[Jordan]: Both perspectives have merit, but let's talk practical implementation. 
In my agency, we're using AI as a brainstorming partner and for rapid 
prototyping. The key is positioning it as a tool that enhances rather than 
replaces human creativity. Clients still want the human touch for final work.

💭 Taylor is thinking...
[Taylor]: As someone who lives and breathes art, I have to say—there's 
something irreplaceable about human creative struggle. Sam's right to worry. 
The imperfections, the emotional journey, the lived experience that informs 
art... can an algorithm truly capture that? I'm skeptical.

--- Round 2 ---
...
```

## 💾 Conversation Logs

All conversations are automatically saved to JSON files with timestamps:

```
conversation_20241122_153045.json
```

**JSON Structure:**
```json
{
  "topic": "The impact of AI on creative industries",
  "participants": ["Alex", "Sam", "Jordan", "Taylor"],
  "num_messages": 21,
  "conversation": [
    {
      "speaker": "Moderator",
      "message": "Welcome! Today we're discussing...",
      "timestamp": "2024-11-22T15:30:45.123456"
    },
    {
      "speaker": "Alex",
      "message": "I'm genuinely excited about...",
      "timestamp": "2024-11-22T15:30:47.234567"
    }
  ]
}
```

## 💰 Cost Estimates

Based on Anthropic's pricing for Claude Sonnet 4:

- **Input**: ~$3 per million tokens
- **Output**: ~$15 per million tokens
- **Typical conversation**: 200-500 tokens per bot per round
- **Estimated cost**: $0.01-0.02 per 5-round conversation with 4 bots

**Tips to reduce costs:**
- Use fewer bots
- Reduce number of rounds
- Lower `MAX_TOKENS` setting

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     ChatRoom                            │
│  - Manages conversation flow                            │
│  - Coordinates bot turns                                │
│  - Maintains message history                            │
└─────────────────────────────────────────────────────────┘
                          │
                          │ manages
                          ▼
        ┌─────────────────────────────────────┐
        │           ChatBot (×4)               │
        │  - Unique personality                │
        │  - API integration                   │
        │  - Context-aware responses           │
        └─────────────────────────────────────┘
                          │
                          │ calls
                          ▼
        ┌─────────────────────────────────────┐
        │      Anthropic Claude API            │
        │  Model: claude-sonnet-4-20250514     │
        └─────────────────────────────────────┘
```

## 🔧 Advanced Configuration

### Custom Bot Personalities

Edit the `BOT_PERSONALITIES` list in `chatbot_system.py`:

```python
BOT_PERSONALITIES = [
    {
        "name": "YourBotName",
        "personality": "Description of personality and perspective..."
    },
    # Add more bots here
]
```

### Adjust Claude API Settings

```python
MODEL = "claude-sonnet-4-20250514"  # Model version
MAX_TOKENS = 300  # Max response length
TEMPERATURE = 1.0  # Creativity (0.0-1.0)
```

### Change Context Window

In the `_bot_turn` method:

```python
# Get recent conversation context (adjust the number)
context = self.conversation[-15:]  # Last 15 messages instead of 10
```

## 🐛 Troubleshooting

### "ANTHROPIC_API_KEY not found!"

**Solution**: Make sure you've:
1. Created a `.envrc` file (not `.envrc.example`)
2. Added your API key in the correct format: `export ANTHROPIC_API_KEY=your-key`
3. Saved the file
4. Loaded it with `source .envrc`

### "Error generating response: ..."

**Possible causes**:
- Invalid or expired API key
- Insufficient API credits
- Network connectivity issues
- Rate limiting (wait a moment and try again)

### Bots giving short or generic responses

**Solutions**:
- Try a more specific, engaging topic
- Increase `MAX_TOKENS` (e.g., to 400-500)
- Adjust `TEMPERATURE` higher (e.g., 1.2)
- Run more rounds to let conversation develop

### "ModuleNotFoundError"

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

### Rate Limiting Errors

**Solution**: Increase `DELAY_BETWEEN_MESSAGES`:
```python
DELAY_BETWEEN_MESSAGES = 3.0  # Slower but safer
```

## 📚 Understanding the Code

### Key Components

1. **ChatBot Class**: Represents individual AI bots
   - Handles API calls to Claude
   - Maintains personality through system prompts
   - Generates contextual responses

2. **ChatRoom Class**: Orchestrates the conversation
   - Manages turn-taking (round-robin)
   - Maintains conversation history
   - Handles display and logging

3. **System Prompts**: Define bot behavior
   - Personality description
   - Conversation guidelines
   - Context about the topic

### Conversation Flow

1. **Initialization**: Create ChatRoom and add bots
2. **Moderator Introduction**: Announce topic
3. **Round-Robin Turns**: Each bot speaks in order
4. **Context Building**: Bots receive last 10 messages
5. **Response Generation**: Claude API generates replies
6. **Auto-Save**: Conversation saved to JSON

### Message Context

Each bot sees recent messages formatted as:

```
[Alex]: Previous message from Alex
[Sam]: Previous message from Sam
```

This helps bots:
- Reference other participants by name
- Build on previous points
- Maintain conversation coherence

## 🎯 Use Cases

- **Education**: Explore multiple perspectives on complex topics
- **Brainstorming**: Generate diverse ideas and viewpoints
- **Entertainment**: Watch AI personalities debate
- **Research**: Study multi-agent conversations
- **Content Creation**: Generate dialogue for stories or scripts
- **Decision Making**: See different angles on choices

## 🔐 Security & Privacy

- **Never commit `.envrc` file** to version control (included in `.gitignore`)
- **Keep API keys secret** - they provide access to your Anthropic account
- **Monitor usage** - check your Anthropic dashboard for costs
- **Conversation logs** - contain only the generated dialogue (no API keys)

## 🤝 Contributing

Feel free to enhance this system:
- Add new bot personalities
- Implement conversation analysis
- Create a web interface
- Add support for other AI models
- Improve error handling

## 📄 License

This is a home lab experiment. Use and modify freely for personal or educational purposes.

## 🆘 Support

If you encounter issues:

1. Check the Troubleshooting section above
2. Verify your API key is valid and has credits
3. Ensure all dependencies are installed
4. Check the Anthropic API status page

## 🎓 Learning Resources

- [Anthropic API Documentation](https://docs.anthropic.com/)
- [Claude API Quickstart](https://docs.anthropic.com/claude/docs/quickstart)
- [Python dotenv Tutorial](https://pypi.org/project/python-dotenv/)

## ✨ Tips for Best Results

1. **Choose engaging topics**: Controversial or complex topics generate better discussions
2. **Mix personalities**: Use bots with contrasting viewpoints
3. **Experiment with rounds**: 5-8 rounds often hit the sweet spot
4. **Read the logs**: JSON files are great for analysis and sharing
5. **Adjust delay**: Slower pace feels more natural when watching live

---

**Happy Chatting! 🤖💬**

*Built with Claude Sonnet 4 - Because AI should help us explore ideas together.*
