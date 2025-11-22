"""
Autonomous Multi-Chatbot System with Dynamic Character and Topic Generation

A sophisticated system that generates unique AI personas and conversation topics dynamically,
then orchestrates natural multi-turn conversations between them using the Anthropic Claude API.
"""

import os
import json
import random
import time
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from anthropic import Anthropic
from dotenv import load_dotenv


# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    """System configuration parameters."""
    MIN_CHARACTERS = 2
    MAX_CHARACTERS = 4
    MIN_CONVERSATION_TURNS = 8
    MAX_CONVERSATION_TURNS = 15
    MAX_TOKENS_PER_RESPONSE = 250
    TEMPERATURE = 1.0
    MODEL = "claude-sonnet-4-20250514"
    THINKING_DELAY = 1.5  # Seconds between messages


# ============================================================================
# ENUMS FOR CHARACTER TRAITS
# ============================================================================

class PersonalityTrait(Enum):
    """Personality trait options for characters."""
    ANALYTICAL = "analytical and logical"
    CREATIVE = "creative and imaginative"
    SKEPTICAL = "skeptical and questioning"
    OPTIMISTIC = "optimistic and enthusiastic"
    PRAGMATIC = "pragmatic and results-oriented"
    IDEALISTIC = "idealistic and principled"
    CAUTIOUS = "cautious and careful"
    BOLD = "bold and adventurous"


class CommunicationStyle(Enum):
    """Communication style preferences."""
    FORMAL = "formal and professional"
    CASUAL = "casual and conversational"
    DIRECT = "direct and concise"
    DIPLOMATIC = "diplomatic and nuanced"
    VERBOSE = "detailed and explanatory"
    WITTY = "witty and engaging"


class ExpertiseDomain(Enum):
    """Knowledge domain specializations."""
    SCIENCE = "natural sciences and research"
    TECHNOLOGY = "technology and engineering"
    PHILOSOPHY = "philosophy and ethics"
    ARTS = "arts and culture"
    BUSINESS = "business and economics"
    PSYCHOLOGY = "psychology and human behavior"
    HISTORY = "history and social sciences"
    ENVIRONMENT = "environmental science and sustainability"


class TopicCategory(Enum):
    """Broad categories for topic generation."""
    TECHNOLOGY = "technology"
    ETHICS = "ethics"
    SOCIETY = "society"
    SCIENCE = "science"
    CULTURE = "culture"
    FUTURE = "future"
    PHILOSOPHY = "philosophy"
    ENVIRONMENT = "environment"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class CharacterProfile:
    """Complete profile for a generated character."""
    name: str
    personality_traits: List[str]
    communication_style: str
    expertise_domains: List[str]
    viewpoint: str
    emotional_expressiveness: str  # low, moderate, high
    formality_level: str  # formal, moderate, casual
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    def get_system_prompt(self, topic: str) -> str:
        """Generate system prompt for this character."""
        return f"""You are {self.name}, participating in a group conversation.

Your Profile:
- Personality: {', '.join(self.personality_traits)}
- Communication Style: {self.communication_style}
- Expertise: {', '.join(self.expertise_domains)}
- Viewpoint: {self.viewpoint}
- Emotional Expressiveness: {self.emotional_expressiveness}
- Formality: {self.formality_level}

Topic: {topic}

Guidelines:
- Stay true to your personality and expertise
- Engage naturally with other participants' points
- Build on, question, or respectfully disagree with previous statements
- Reference other speakers by name when addressing their points
- Keep responses to 2-4 sentences
- Show your unique perspective and expertise
- Maintain consistency with your character profile

Respond naturally as {self.name} would."""


@dataclass
class ConversationTurn:
    """Single turn in the conversation."""
    speaker: str
    message: str
    timestamp: str
    turn_number: int


@dataclass
class ConversationSession:
    """Complete conversation session data."""
    topic: str
    topic_context: str
    characters: List[CharacterProfile]
    turns: List[ConversationTurn]
    start_time: str
    end_time: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "topic": self.topic,
            "topic_context": self.topic_context,
            "characters": [char.to_dict() for char in self.characters],
            "turns": [asdict(turn) for turn in self.turns],
            "start_time": self.start_time,
            "end_time": self.end_time,
            "total_turns": len(self.turns)
        }


# ============================================================================
# CHARACTER GENERATOR (Factory Pattern)
# ============================================================================

class CharacterGenerator:
    """Factory for generating unique character profiles."""
    
    # Name pools for variety
    FIRST_NAMES = [
        "Alex", "Jordan", "Morgan", "Casey", "Taylor", "Riley", 
        "Avery", "Quinn", "Sage", "Dakota", "Rowan", "Skylar"
    ]
    
    def __init__(self, api_client: Anthropic):
        """Initialize with API client for enhanced generation."""
        self.api_client = api_client
        self.used_names = set()
    
    def generate_character(self) -> CharacterProfile:
        """Generate a unique character with random traits."""
        # Select unique name
        available_names = [n for n in self.FIRST_NAMES if n not in self.used_names]
        if not available_names:
            self.used_names.clear()
            available_names = self.FIRST_NAMES
        
        name = random.choice(available_names)
        self.used_names.add(name)
        
        # Random trait selection
        personality_traits = random.sample(
            [trait.value for trait in PersonalityTrait],
            k=random.randint(2, 3)
        )
        
        communication_style = random.choice([style.value for style in CommunicationStyle])
        
        expertise_domains = random.sample(
            [domain.value for domain in ExpertiseDomain],
            k=random.randint(1, 2)
        )
        
        # Generate viewpoint using AI
        viewpoint = self._generate_viewpoint(personality_traits, expertise_domains)
        
        # Random expressiveness and formality
        emotional_expressiveness = random.choice(["low", "moderate", "high"])
        formality_level = random.choice(["formal", "moderate", "casual"])
        
        return CharacterProfile(
            name=name,
            personality_traits=personality_traits,
            communication_style=communication_style,
            expertise_domains=expertise_domains,
            viewpoint=viewpoint,
            emotional_expressiveness=emotional_expressiveness,
            formality_level=formality_level
        )
    
    def _generate_viewpoint(self, personality_traits: List[str], expertise: List[str]) -> str:
        """Generate a unique viewpoint based on traits and expertise."""
        viewpoints = [
            "emphasizes practical applications and real-world impact",
            "focuses on ethical implications and social responsibility",
            "values innovation and pushing boundaries",
            "prioritizes evidence and data-driven decisions",
            "considers long-term consequences and sustainability",
            "advocates for inclusive and equitable approaches",
            "balances tradition with progressive change",
            "questions mainstream assumptions and norms"
        ]
        return random.choice(viewpoints)
    
    def generate_multiple(self, count: int) -> List[CharacterProfile]:
        """Generate multiple unique characters."""
        return [self.generate_character() for _ in range(count)]


# ============================================================================
# TOPIC GENERATOR (Factory Pattern)
# ============================================================================

class TopicGenerator:
    """Factory for generating conversation topics."""
    
    def __init__(self, api_client: Anthropic):
        """Initialize with API client."""
        self.api_client = api_client
    
    def generate_topic(self) -> Tuple[str, str]:
        """
        Generate a discussion-worthy topic with context.
        
        Returns:
            Tuple of (topic, context_description)
        """
        category = random.choice([cat.value for cat in TopicCategory])
        
        # Use AI to generate specific, engaging topic
        prompt = f"""Generate a specific, thought-provoking discussion topic in the category of {category}.

Requirements:
- Make it specific enough for focused discussion but broad enough for multiple perspectives
- It should be interesting and capable of generating multi-turn conversations
- Include real-world relevance or current relevance
- Should allow for both agreement and respectful disagreement

Format your response as:
TOPIC: [The specific topic in one sentence]
CONTEXT: [2-3 sentences of context explaining why this topic matters]"""

        try:
            response = self.api_client.messages.create(
                model=Config.MODEL,
                max_tokens=300,
                temperature=1.0,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.content[0].text
            
            # Parse response
            if "TOPIC:" in content and "CONTEXT:" in content:
                topic_part = content.split("CONTEXT:")[0].replace("TOPIC:", "").strip()
                context_part = content.split("CONTEXT:")[1].strip()
                return topic_part, context_part
            else:
                # Fallback if parsing fails
                return self._generate_fallback_topic(category)
                
        except Exception as e:
            print(f"⚠️  Topic generation error: {e}. Using fallback.")
            return self._generate_fallback_topic(category)
    
    def _generate_fallback_topic(self, category: str) -> Tuple[str, str]:
        """Generate fallback topic if AI generation fails."""
        fallback_topics = {
            "technology": (
                "The role of open-source software in shaping tech industry standards",
                "Open-source movements have transformed how software is developed and distributed, raising questions about sustainability, corporate involvement, and community governance."
            ),
            "ethics": (
                "Balancing personal privacy with public safety in the digital age",
                "As surveillance technology advances, societies must navigate the tension between individual privacy rights and collective security needs."
            ),
            "society": (
                "The changing nature of work in an increasingly automated world",
                "Automation and AI are reshaping employment landscapes, prompting discussions about job displacement, reskilling, and the future of human labor."
            ),
            "science": (
                "The implications of CRISPR gene editing for human evolution",
                "Gene editing technology offers unprecedented control over human genetics, raising scientific, ethical, and social questions about enhancement and equity."
            ),
            "culture": (
                "How streaming platforms are transforming content creation and consumption",
                "The shift from traditional media to streaming services has changed how stories are told, funded, and experienced by audiences worldwide."
            ),
            "future": (
                "Preparing education systems for jobs that don't yet exist",
                "Rapid technological change demands educational approaches that emphasize adaptability, creativity, and lifelong learning over specific skill training."
            ),
            "philosophy": (
                "The nature of consciousness in the age of artificial intelligence",
                "As AI systems become more sophisticated, philosophers and scientists debate what constitutes consciousness and whether machines could possess it."
            ),
            "environment": (
                "Individual responsibility versus systemic change in addressing climate issues",
                "Climate action requires both personal lifestyle changes and large-scale policy reforms, but the balance between these approaches remains debated."
            )
        }
        
        return fallback_topics.get(category, fallback_topics["technology"])


# ============================================================================
# CONVERSATION ORCHESTRATOR (Strategy Pattern)
# ============================================================================

class ConversationOrchestrator:
    """Manages the multi-turn conversation between characters."""
    
    def __init__(self, api_client: Anthropic, characters: List[CharacterProfile], 
                 topic: str, topic_context: str):
        """Initialize conversation orchestrator."""
        self.api_client = api_client
        self.characters = characters
        self.topic = topic
        self.topic_context = topic_context
        self.conversation_history: List[ConversationTurn] = []
        self.turn_count = 0
    
    def start_conversation(self, max_turns: int) -> ConversationSession:
        """
        Orchestrate the conversation between characters.
        
        Args:
            max_turns: Maximum number of conversation turns
            
        Returns:
            Complete conversation session
        """
        session = ConversationSession(
            topic=self.topic,
            topic_context=self.topic_context,
            characters=self.characters,
            turns=[],
            start_time=datetime.now().isoformat()
        )
        
        # Opening statement by moderator
        opening = f"Welcome everyone! Today we're discussing: {self.topic}\n\n{self.topic_context}"
        self._add_turn("Moderator", opening, session)
        self._display_turn("Moderator", opening, 0)
        
        time.sleep(Config.THINKING_DELAY)
        
        # Main conversation loop
        current_speaker_idx = 0
        
        for turn in range(1, max_turns + 1):
            # Determine next speaker (with some randomness for natural flow)
            if turn <= len(self.characters):
                # First round: everyone speaks once
                speaker = self.characters[current_speaker_idx]
                current_speaker_idx = (current_speaker_idx + 1) % len(self.characters)
            else:
                # Later rounds: more natural selection
                speaker = self._select_next_speaker()
            
            # Generate response
            response = self._generate_response(speaker)
            
            if response:
                self._add_turn(speaker.name, response, session)
                self._display_turn(speaker.name, response, turn)
                time.sleep(Config.THINKING_DELAY)
            
            # Check for natural conclusion
            if turn >= Config.MIN_CONVERSATION_TURNS and self._should_conclude(turn, max_turns):
                break
        
        session.end_time = datetime.now().isoformat()
        return session
    
    def _select_next_speaker(self) -> CharacterProfile:
        """Select next speaker based on conversation flow."""
        # Prefer characters who haven't spoken recently
        recent_speakers = [turn.speaker for turn in self.conversation_history[-3:]]
        
        available = [char for char in self.characters 
                    if char.name not in recent_speakers[-1:]]  # Avoid immediate repeat
        
        if not available:
            available = self.characters
        
        # Add some randomness
        return random.choice(available)
    
    def _generate_response(self, character: CharacterProfile) -> str:
        """Generate response for a character based on conversation context."""
        print(f"💭 {character.name} is thinking...")
        
        # Build context from recent conversation
        context = self._build_context_for_character(character)
        
        try:
            response = self.api_client.messages.create(
                model=Config.MODEL,
                max_tokens=Config.MAX_TOKENS_PER_RESPONSE,
                temperature=Config.TEMPERATURE,
                system=character.get_system_prompt(self.topic),
                messages=context
            )
            
            return response.content[0].text
            
        except Exception as e:
            print(f"❌ Error generating response for {character.name}: {e}")
            return None
    
    def _build_context_for_character(self, character: CharacterProfile) -> List[Dict]:
        """Build conversation context for character's perspective."""
        if not self.conversation_history:
            return [{"role": "user", "content": "Please share your initial thoughts on this topic."}]
        
        messages = []
        
        # Get recent history (last 8 turns for context)
        recent_turns = self.conversation_history[-8:]
        
        for turn in recent_turns:
            if turn.speaker == character.name:
                # This character's previous messages
                messages.append({
                    "role": "assistant",
                    "content": turn.message
                })
            else:
                # Other participants' messages
                content = f"[{turn.speaker}]: {turn.message}"
                
                if messages and messages[-1]["role"] == "user":
                    messages[-1]["content"] += "\n\n" + content
                else:
                    messages.append({
                        "role": "user",
                        "content": content
                    })
        
        # Ensure ending with user message
        if not messages or messages[-1]["role"] == "assistant":
            messages.append({
                "role": "user",
                "content": "Please continue the discussion."
            })
        
        return messages
    
    def _should_conclude(self, current_turn: int, max_turns: int) -> bool:
        """Determine if conversation should naturally conclude."""
        # Simple heuristic: conclude if near max turns
        return current_turn >= max_turns * 0.9
    
    def _add_turn(self, speaker: str, message: str, session: ConversationSession) -> None:
        """Add a turn to conversation history."""
        turn = ConversationTurn(
            speaker=speaker,
            message=message,
            timestamp=datetime.now().isoformat(),
            turn_number=self.turn_count
        )
        self.conversation_history.append(turn)
        session.turns.append(turn)
        self.turn_count += 1
    
    def _display_turn(self, speaker: str, message: str, turn_number: int) -> None:
        """Display a conversation turn."""
        if speaker == "Moderator":
            print(f"\n{'='*70}")
            print(f"[{speaker}]: {message}")
            print(f"{'='*70}\n")
        else:
            print(f"\r[{speaker}]: {message}\n")


# ============================================================================
# MAIN SYSTEM
# ============================================================================

class AutonomousMultiChatbotSystem:
    """Main system orchestrating the entire autonomous conversation."""
    
    def __init__(self, api_key: str):
        """Initialize the system with API key."""
        self.api_client = Anthropic(api_key=api_key)
        self.character_generator = CharacterGenerator(self.api_client)
        self.topic_generator = TopicGenerator(self.api_client)
    
    def run_session(self, num_characters: Optional[int] = None, 
                   num_turns: Optional[int] = None) -> ConversationSession:
        """
        Run a complete autonomous conversation session.
        
        Args:
            num_characters: Number of characters (random if None)
            num_turns: Number of conversation turns (random if None)
            
        Returns:
            Complete conversation session data
        """
        print("🤖 Autonomous Multi-Chatbot System")
        print("=" * 70)
        print("🎲 Generating unique characters and conversation topic...\n")
        
        # Determine parameters
        if num_characters is None:
            num_characters = random.randint(Config.MIN_CHARACTERS, Config.MAX_CHARACTERS)
        
        if num_turns is None:
            num_turns = random.randint(Config.MIN_CONVERSATION_TURNS, Config.MAX_CONVERSATION_TURNS)
        
        # Generate characters
        print(f"👥 Generating {num_characters} unique characters...")
        characters = self.character_generator.generate_multiple(num_characters)
        
        # Display character profiles
        self._display_character_profiles(characters)
        
        # Generate topic
        print("\n📋 Generating discussion topic...")
        topic, topic_context = self.topic_generator.generate_topic()
        
        # Display the generated topic
        print(f"\n{'='*70}")
        print("DISCUSSION TOPIC")
        print(f"{'='*70}")
        print(f"📌 {topic}")
        print(f"\n💡 Context: {topic_context}")
        print(f"{'='*70}")
        
        print(f"\n✅ Setup Complete!")
        print(f"   Characters: {num_characters}")
        print(f"   Max Turns: {num_turns}")
        print(f"\nStarting conversation in 3 seconds...\n")
        time.sleep(3)
        
        # Create orchestrator and run conversation
        orchestrator = ConversationOrchestrator(
            self.api_client,
            characters,
            topic,
            topic_context
        )
        
        session = orchestrator.start_conversation(num_turns)
        
        # Display summary
        self._display_summary(session)
        
        # Save to file
        self._save_session(session)
        
        return session
    
    def _display_character_profiles(self, characters: List[CharacterProfile]) -> None:
        """Display generated character profiles."""
        print("\n" + "=" * 70)
        print("CHARACTER PROFILES")
        print("=" * 70)
        
        for char in characters:
            print(f"\n🎭 {char.name}")
            print(f"   Personality: {', '.join(char.personality_traits)}")
            print(f"   Style: {char.communication_style}")
            print(f"   Expertise: {', '.join(char.expertise_domains)}")
            print(f"   Viewpoint: {char.viewpoint}")
            print(f"   Expression: {char.emotional_expressiveness} | Formality: {char.formality_level}")
    
    def _display_summary(self, session: ConversationSession) -> None:
        """Display conversation summary."""
        print("\n" + "=" * 70)
        print("✅ CONVERSATION COMPLETED")
        print("=" * 70)
        print(f"📊 Total turns: {len(session.turns)}")
        print(f"👥 Participants: {', '.join([c.name for c in session.characters])}")
        print(f"🕐 Started: {session.start_time}")
        print(f"🕐 Ended: {session.end_time}")
        print("=" * 70)
    
    def _save_session(self, session: ConversationSession) -> str:
        """Save conversation session to JSON file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"autonomous_conversation_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(session.to_dict(), f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Conversation saved to: {filename}")
        return filename


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def load_api_key() -> str:
    """Load API key from environment."""
    load_dotenv()
    api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY not found!\n"
            "Please set your API key in the .envrc file and source it."
        )
    
    return api_key


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main function to run the autonomous system."""
    try:
        # Load API key
        api_key = load_api_key()
        
        # Create and run system
        system = AutonomousMultiChatbotSystem(api_key)
        
        # Run session with random parameters
        session = system.run_session()
        
        print("\n✨ Thank you for using the Autonomous Multi-Chatbot System!")
        
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
    except KeyboardInterrupt:
        print("\n\n⚠️  Conversation interrupted by user.")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
