"""
Autonomous Multi-Chatbot Conversation System

A system where multiple AI chatbots have autonomous conversations with each other
about specified topics using the Anthropic Claude API.
"""

import os
import json
import time
from datetime import datetime
from typing import List, Dict, Optional
from anthropic import Anthropic
from dotenv import load_dotenv

# ============================================================================
# CONFIGURATION - Edit these values to customize your conversation!
# ============================================================================

TOPIC = "The impact of AI on creative industries"
NUM_BOTS = 4  # Choose 2-6 bots
NUM_ROUNDS = 5  # Number of conversation rounds
DELAY_BETWEEN_MESSAGES = 2.0  # Seconds between messages (simulate thinking time)

# Claude API Configuration
MODEL = "claude-sonnet-4-20250514"
MAX_TOKENS = 300
TEMPERATURE = 1.0

# ============================================================================
# BOT PERSONALITIES
# ============================================================================

BOT_PERSONALITIES = [
    {
        "name": "Alex",
        "personality": "An optimistic tech enthusiast who is excited about possibilities and innovation. You focus on opportunities and positive outcomes."
    },
    {
        "name": "Sam",
        "personality": "A critical skeptic who questions assumptions and looks for potential problems. You're thoughtful but cautious about new developments."
    },
    {
        "name": "Jordan",
        "personality": "A practical professional who focuses on real-world applications and implementation. You care about what actually works in practice."
    },
    {
        "name": "Taylor",
        "personality": "A creative artist who deeply values human expression and artistic authenticity. You think about the emotional and cultural dimensions."
    },
    {
        "name": "Morgan",
        "personality": "A data-driven analyst who wants evidence, numbers, and concrete examples. You approach topics scientifically and empirically."
    },
    {
        "name": "Riley",
        "personality": "An empathetic advocate who considers human impact and social consequences. You prioritize people's wellbeing and ethical considerations."
    }
]


# ============================================================================
# CHATBOT CLASS
# ============================================================================

class ChatBot:
    """
    Represents an individual AI chatbot with a unique personality.
    
    Each bot can generate contextual responses based on the ongoing conversation
    while maintaining their distinct personality traits.
    """
    
    def __init__(self, name: str, personality: str, api_key: str):
        """
        Initialize a chatbot.
        
        Args:
            name: The bot's name (used in conversation)
            personality: Description of the bot's personality and perspective
            api_key: Anthropic API key for making API calls
        """
        self.name = name
        self.personality = personality
        self.client = Anthropic(api_key=api_key)
        
    def generate_response(self, conversation_context: List[Dict], topic: str) -> str:
        """
        Generate a contextual response based on the conversation history.
        
        Args:
            conversation_context: Recent messages from the conversation
            topic: The discussion topic
            
        Returns:
            The bot's response as a string
        """
        # Build the system prompt that defines the bot's role and personality
        system_prompt = self._build_system_prompt(topic)
        
        # Build conversation history for context
        messages = self._build_messages(conversation_context)
        
        try:
            # Call Claude API to generate response
            response = self.client.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE,
                system=system_prompt,
                messages=messages
            )
            
            # Extract text from response
            return response.content[0].text
            
        except Exception as e:
            return f"[Error generating response: {str(e)}]"
    
    def _build_system_prompt(self, topic: str) -> str:
        """Create the system prompt that defines the bot's behavior."""
        return f"""You are {self.name}, a participant in a group conversation.

Your personality: {self.personality}

Topic of discussion: {topic}

Guidelines:
- Engage naturally and respectfully with other participants
- Build on what others have said in the conversation
- Share your perspective in 2-4 sentences
- Occasionally address other participants by name
- Stay on topic but feel free to bring new angles
- Be constructive and add value to the discussion
- Maintain your unique perspective and personality

Keep your responses concise and conversational."""
    
    def _build_messages(self, conversation_context: List[Dict]) -> List[Dict]:
        """Convert conversation history into Claude API message format."""
        if not conversation_context:
            # Start the conversation
            return [{"role": "user", "content": "Please share your thoughts on this topic."}]
        
        # Build message history
        messages = []
        
        # Group messages by role (alternating user/assistant)
        # For group conversation, we treat all other bots as "user" and this bot as "assistant"
        for msg in conversation_context:
            if msg["speaker"] == self.name:
                # This bot's previous messages
                messages.append({
                    "role": "assistant",
                    "content": msg["message"]
                })
            else:
                # Other participants' messages (treated as user input)
                content = f"[{msg['speaker']}]: {msg['message']}"
                
                # If the last message was also a "user" message, combine them
                if messages and messages[-1]["role"] == "user":
                    messages[-1]["content"] += "\n\n" + content
                else:
                    messages.append({
                        "role": "user",
                        "content": content
                    })
        
        # Ensure we end with a user message (API requirement)
        if not messages or messages[-1]["role"] == "assistant":
            messages.append({
                "role": "user",
                "content": "Please continue the discussion."
            })
        
        return messages


# ============================================================================
# CHATROOM CLASS
# ============================================================================

class ChatRoom:
    """
    Manages the autonomous conversation between multiple chatbots.
    
    Handles turn-taking, message history, and conversation flow.
    """
    
    def __init__(self, topic: str):
        """
        Initialize a chat room.
        
        Args:
            topic: The discussion topic for the conversation
        """
        self.topic = topic
        self.bots: List[ChatBot] = []
        self.conversation: List[Dict] = []
        
    def add_bot(self, bot: ChatBot) -> None:
        """Add a bot to the chat room."""
        self.bots.append(bot)
        print(f"✓ Added {bot.name} to the chat room")
        
    def start_conversation(self, num_rounds: int, delay: float = 2.0) -> None:
        """
        Start the autonomous conversation.
        
        Args:
            num_rounds: Number of rounds (each bot speaks once per round)
            delay: Seconds to wait between messages
        """
        if not self.bots:
            print("❌ Error: No bots in the chat room!")
            return
        
        # Print header
        self._print_header()
        
        # Moderator introduction
        intro_message = f"Welcome! Today we're discussing: {self.topic}"
        self._add_message("Moderator", intro_message)
        print(f"\n[Moderator]: {intro_message}\n")
        time.sleep(delay)
        
        # Run conversation rounds
        for round_num in range(1, num_rounds + 1):
            print(f"--- Round {round_num} ---\n")
            
            # Each bot takes a turn
            for bot in self.bots:
                self._bot_turn(bot, delay)
            
            print()  # Blank line between rounds
        
        # Print summary
        self._print_summary()
    
    def _bot_turn(self, bot: ChatBot, delay: float) -> None:
        """Handle a single bot's turn in the conversation."""
        # Show thinking indicator
        print(f"💭 {bot.name} is thinking...")
        
        # Get recent conversation context (last 10 messages)
        context = self.conversation[-10:] if len(self.conversation) > 10 else self.conversation
        
        # Generate response
        response = bot.generate_response(context, self.topic)
        
        # Add to conversation history
        self._add_message(bot.name, response)
        
        # Display the message
        print(f"\r[{bot.name}]: {response}\n")
        
        # Delay before next message
        time.sleep(delay)
    
    def _add_message(self, speaker: str, message: str) -> None:
        """Add a message to the conversation history."""
        self.conversation.append({
            "speaker": speaker,
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
    
    def _print_header(self) -> None:
        """Print the conversation header."""
        bot_names = ", ".join([bot.name for bot in self.bots])
        
        print("\n" + "=" * 70)
        print("🤖 AUTONOMOUS CHATBOT CONVERSATION")
        print("=" * 70)
        print(f"📌 TOPIC: {self.topic}")
        print(f"👥 PARTICIPANTS: {bot_names}")
        print("=" * 70)
    
    def _print_summary(self) -> None:
        """Print conversation summary."""
        print("=" * 70)
        print("✅ CONVERSATION COMPLETED")
        print(f"💾 Total messages: {len(self.conversation)}")
        print("=" * 70)
    
    def save_conversation(self, filename: Optional[str] = None) -> str:
        """
        Save the conversation to a JSON file.
        
        Args:
            filename: Optional custom filename. If not provided, uses timestamp.
            
        Returns:
            The filename where conversation was saved
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"conversation_{timestamp}.json"
        
        # Prepare data for JSON export
        data = {
            "topic": self.topic,
            "participants": [bot.name for bot in self.bots],
            "num_messages": len(self.conversation),
            "conversation": self.conversation
        }
        
        # Save to file
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"📄 Conversation saved to: {filename}\n")
        return filename


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_default_bots(api_key: str, num_bots: int) -> List[ChatBot]:
    """
    Create default bots from the predefined personalities.
    
    Args:
        api_key: Anthropic API key
        num_bots: Number of bots to create (2-6)
        
    Returns:
        List of ChatBot instances
    """
    num_bots = max(2, min(num_bots, len(BOT_PERSONALITIES)))
    bots = []
    
    for i in range(num_bots):
        personality_config = BOT_PERSONALITIES[i]
        bot = ChatBot(
            name=personality_config["name"],
            personality=personality_config["personality"],
            api_key=api_key
        )
        bots.append(bot)
    
    return bots


def load_api_key() -> str:
    """
    Load the Anthropic API key from environment variables.
    
    Returns:
        API key string
        
    Raises:
        ValueError: If API key is not found
    """
    load_dotenv()
    api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY not found!\n"
            "Please create a .env file with your API key.\n"
            "See .env.example for the format."
        )
    
    return api_key


# ============================================================================
# MAIN FUNCTION
# ============================================================================

def main():
    """Main function to run the autonomous chatbot system."""
    print("🚀 Starting Autonomous Multi-Chatbot System...\n")
    
    try:
        # Load API key
        api_key = load_api_key()
        
        # Setup chat room
        print("⚙️  Setting up chat room...")
        chat_room = ChatRoom(topic=TOPIC)
        
        # Create and add bots
        bots = create_default_bots(api_key, NUM_BOTS)
        for bot in bots:
            chat_room.add_bot(bot)
        
        print()  # Blank line
        
        # Start the conversation
        chat_room.start_conversation(
            num_rounds=NUM_ROUNDS,
            delay=DELAY_BETWEEN_MESSAGES
        )
        
        # Save conversation to file
        chat_room.save_conversation()
        
        print("✨ Thank you for using the Autonomous Multi-Chatbot System!")
        
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        print("\nPlease check your configuration and try again.")


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    main()
