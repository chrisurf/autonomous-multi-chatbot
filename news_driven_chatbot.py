"""
News-Driven Autonomous Multi-Chatbot System

An enhanced autonomous conversation system that uses real-time news from Brave Search API
to generate dynamic discussion topics. Multiple AI personas debate and discuss current events
with full context awareness of the source article.
"""

import os
import json
import random
import time
import requests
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
    MIN_CONVERSATION_TURNS = 10
    MAX_CONVERSATION_TURNS = 15
    MAX_TOKENS_PER_RESPONSE = 300
    TEMPERATURE = 1.0
    MODEL = "claude-sonnet-4-20250514"
    THINKING_DELAY = 1.5
    
    # Brave Search Configuration
    BRAVE_API_ENDPOINT = "https://api.search.brave.com/res/v1/news/search"
    NEWS_SEARCH_COUNT = 20  # Number of articles to fetch
    NEWS_FRESHNESS = "pw"  # Past week (options: pd=past day, pw=past week, pm=past month)
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # Seconds


# ============================================================================
# ENUMS
# ============================================================================

class NewsCategory(Enum):
    """News categories for search."""
    TECHNOLOGY = "technology artificial intelligence"
    POLITICS = "politics governance policy"
    SCIENCE = "science health research"
    BUSINESS = "business economy markets"
    ENVIRONMENT = "environment climate sustainability"
    CULTURE = "culture society trends"
    INTERNATIONAL = "international relations world affairs"
    SPACE = "space exploration astronomy"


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


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class NewsArticle:
    """Represents a news article from Brave Search."""
    title: str
    description: str
    url: str
    source: str
    published_date: str
    category: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class CharacterProfile:
    """Complete profile for a generated character."""
    name: str
    personality_traits: List[str]
    communication_style: str
    expertise_domains: List[str]
    viewpoint: str
    emotional_expressiveness: str
    formality_level: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    def get_system_prompt(self, topic: str, article_context: str) -> str:
        """Generate system prompt for this character with news context."""
        return f"""You are {self.name}, participating in a group conversation about a current news article.

Your Profile:
- Personality: {', '.join(self.personality_traits)}
- Communication Style: {self.communication_style}
- Expertise: {', '.join(self.expertise_domains)}
- Viewpoint: {self.viewpoint}
- Emotional Expressiveness: {self.emotional_expressiveness}
- Formality: {self.formality_level}

News Article Context:
{article_context}

Discussion Topic: {topic}

Guidelines:
- Stay true to your personality and expertise
- Reference specific details from the article when relevant
- Engage naturally with other participants' points
- Build on, question, or respectfully disagree with previous statements
- Reference other speakers by name when addressing their points
- Keep responses to 2-4 sentences
- Show your unique perspective informed by the news context
- Maintain consistency with your character profile

Respond naturally as {self.name} would, informed by the article details."""


@dataclass
class ConversationTurn:
    """Single turn in the conversation."""
    speaker: str
    message: str
    timestamp: str
    turn_number: int


@dataclass
class NewsConversationSession:
    """Complete conversation session data with news context."""
    news_article: NewsArticle
    topic: str
    topic_context: str
    characters: List[CharacterProfile]
    turns: List[ConversationTurn]
    start_time: str
    end_time: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "news_article": self.news_article.to_dict(),
            "topic": self.topic,
            "topic_context": self.topic_context,
            "characters": [char.to_dict() for char in self.characters],
            "turns": [asdict(turn) for turn in self.turns],
            "start_time": self.start_time,
            "end_time": self.end_time,
            "total_turns": len(self.turns)
        }


# ============================================================================
# NEWS SEARCH SERVICE
# ============================================================================

class NewsSearchService:
    """Service for fetching news articles from Brave Search API."""
    
    def __init__(self, api_key: str):
        """Initialize with Brave API key."""
        self.api_key = api_key
        self.headers = {
            "Accept": "application/json",
            "X-Subscription-Token": api_key
        }
    
    def search_news(self, category: NewsCategory, count: int = 20) -> List[Dict]:
        """
        Search for news articles in a specific category.
        
        Args:
            category: News category to search
            count: Number of results to return
            
        Returns:
            List of news article dictionaries
        """
        params = {
            "q": category.value,
            "count": count,
            "freshness": Config.NEWS_FRESHNESS,
            "text_decorations": False
        }
        
        for attempt in range(Config.MAX_RETRIES):
            try:
                print(f"   Searching Brave News API (attempt {attempt + 1}/{Config.MAX_RETRIES})...")
                
                response = requests.get(
                    Config.BRAVE_API_ENDPOINT,
                    headers=self.headers,
                    params=params,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    results = data.get("results", [])
                    print(f"   ✓ Found {len(results)} news articles")
                    return results
                
                elif response.status_code == 429:
                    print(f"   ⚠️  Rate limited. Waiting {Config.RETRY_DELAY}s...")
                    time.sleep(Config.RETRY_DELAY)
                    continue
                
                else:
                    print(f"   ⚠️  API returned status {response.status_code}")
                    if attempt < Config.MAX_RETRIES - 1:
                        time.sleep(Config.RETRY_DELAY)
                        continue
                    return []
                    
            except requests.exceptions.RequestException as e:
                print(f"   ⚠️  Request error: {e}")
                if attempt < Config.MAX_RETRIES - 1:
                    time.sleep(Config.RETRY_DELAY)
                    continue
                return []
        
        return []


# ============================================================================
# ARTICLE SELECTOR
# ============================================================================

class ArticleSelector:
    """Selects and processes news articles."""
    
    @staticmethod
    def select_random_article(articles: List[Dict], category: str) -> Optional[NewsArticle]:
        """
        Randomly select an article from search results.
        
        Args:
            articles: List of article dictionaries from Brave Search
            category: News category name
            
        Returns:
            NewsArticle object or None if no valid articles
        """
        if not articles:
            return None
        
        # Filter articles with sufficient content
        valid_articles = [
            article for article in articles
            if article.get("title") and article.get("description")
        ]
        
        if not valid_articles:
            return None
        
        # Randomly select one
        selected = random.choice(valid_articles)
        
        return NewsArticle(
            title=selected.get("title", ""),
            description=selected.get("description", ""),
            url=selected.get("url", ""),
            source=selected.get("source", {}).get("name", "Unknown Source"),
            published_date=selected.get("age", "Recently"),
            category=category
        )


# ============================================================================
# NEWS-BASED TOPIC GENERATOR
# ============================================================================

class NewsBasedTopicGenerator:
    """Generates discussion topics based on news articles."""
    
    def __init__(self, api_client: Anthropic):
        """Initialize with API client."""
        self.api_client = api_client
    
    def generate_topic(self, article: NewsArticle) -> Tuple[str, str]:
        """
        Generate a discussion topic based on a news article.
        
        Args:
            article: NewsArticle object
            
        Returns:
            Tuple of (topic, context_description)
        """
        prompt = f"""Based on this news article, generate a thought-provoking discussion topic that explores deeper implications, multiple perspectives, or controversial aspects.

Article Title: {article.title}
Article Description: {article.description}
Source: {article.source}

Requirements:
- Create a specific discussion question or topic that goes beyond the surface news
- Make it suitable for debate with multiple valid perspectives
- Encourage exploration of implications, ethics, or broader context
- Keep the topic concise but meaningful

Format your response as:
TOPIC: [One clear discussion topic/question]
CONTEXT: [2-3 sentences explaining why this topic matters and what angles to consider]"""

        try:
            response = self.api_client.messages.create(
                model=Config.MODEL,
                max_tokens=400,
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
                # Fallback parsing
                lines = content.strip().split('\n')
                topic = lines[0].replace("TOPIC:", "").strip()
                context = ' '.join(lines[1:]).replace("CONTEXT:", "").strip()
                return topic, context
                
        except Exception as e:
            print(f"   ⚠️  Topic generation error: {e}")
            # Fallback topic based on article title
            return (
                f"The implications and various perspectives on: {article.title}",
                f"This news from {article.source} raises important questions about impacts, ethics, and future directions. Let's explore different viewpoints."
            )


# ============================================================================
# CHARACTER GENERATOR
# ============================================================================

class CharacterGenerator:
    """Factory for generating unique character profiles."""
    
    FIRST_NAMES = [
        "Alex", "Jordan", "Morgan", "Casey", "Taylor", "Riley",
        "Avery", "Quinn", "Sage", "Dakota", "Rowan", "Skylar"
    ]
    
    def __init__(self):
        """Initialize character generator."""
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
        
        viewpoint = random.choice([
            "emphasizes practical applications and real-world impact",
            "focuses on ethical implications and social responsibility",
            "values innovation and pushing boundaries",
            "prioritizes evidence and data-driven decisions",
            "considers long-term consequences and sustainability",
            "advocates for inclusive and equitable approaches",
            "balances tradition with progressive change",
            "questions mainstream assumptions and norms"
        ])
        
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
    
    def generate_multiple(self, count: int) -> List[CharacterProfile]:
        """Generate multiple unique characters."""
        return [self.generate_character() for _ in range(count)]


# ============================================================================
# CONVERSATION ORCHESTRATOR
# ============================================================================

class NewsConversationOrchestrator:
    """Manages the multi-turn conversation about news."""
    
    def __init__(self, api_client: Anthropic, characters: List[CharacterProfile],
                 topic: str, topic_context: str, article: NewsArticle):
        """Initialize conversation orchestrator with news context."""
        self.api_client = api_client
        self.characters = characters
        self.topic = topic
        self.topic_context = topic_context
        self.article = article
        self.conversation_history: List[ConversationTurn] = []
        self.turn_count = 0
        
        # Build article context string for characters
        self.article_context = f"""Article: "{article.title}"
Source: {article.source}
Published: {article.published_date}
Summary: {article.description}
URL: {article.url}"""
    
    def start_conversation(self, max_turns: int) -> NewsConversationSession:
        """
        Orchestrate the conversation between characters.
        
        Args:
            max_turns: Maximum number of conversation turns
            
        Returns:
            Complete conversation session
        """
        session = NewsConversationSession(
            news_article=self.article,
            topic=self.topic,
            topic_context=self.topic_context,
            characters=self.characters,
            turns=[],
            start_time=datetime.now().isoformat()
        )
        
        # Opening statement
        opening = f"""Welcome everyone! Today we're discussing a current news story:

"{self.article.title}"

Source: {self.article.source} | Published: {self.article.published_date}

Article Summary: {self.article.description}

Our Discussion Topic: {self.topic}

{self.topic_context}"""
        
        self._add_turn("Moderator", opening, session)
        self._display_turn("Moderator", opening, 0)
        time.sleep(Config.THINKING_DELAY)
        
        # Main conversation loop
        current_speaker_idx = 0
        
        for turn in range(1, max_turns + 1):
            # Determine next speaker
            if turn <= len(self.characters):
                speaker = self.characters[current_speaker_idx]
                current_speaker_idx = (current_speaker_idx + 1) % len(self.characters)
            else:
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
        recent_speakers = [turn.speaker for turn in self.conversation_history[-3:]]
        available = [char for char in self.characters if char.name not in recent_speakers[-1:]]
        
        if not available:
            available = self.characters
        
        return random.choice(available)
    
    def _generate_response(self, character: CharacterProfile) -> str:
        """Generate response for a character with news context."""
        print(f"💭 {character.name} is thinking...")
        
        context = self._build_context_for_character(character)
        
        try:
            response = self.api_client.messages.create(
                model=Config.MODEL,
                max_tokens=Config.MAX_TOKENS_PER_RESPONSE,
                temperature=Config.TEMPERATURE,
                system=character.get_system_prompt(self.topic, self.article_context),
                messages=context
            )
            
            return response.content[0].text
            
        except Exception as e:
            print(f"❌ Error generating response for {character.name}: {e}")
            return None
    
    def _build_context_for_character(self, character: CharacterProfile) -> List[Dict]:
        """Build conversation context for character's perspective."""
        if not self.conversation_history:
            return [{"role": "user", "content": "Please share your initial thoughts on this news and topic."}]
        
        messages = []
        recent_turns = self.conversation_history[-8:]
        
        for turn in recent_turns:
            if turn.speaker == character.name:
                messages.append({
                    "role": "assistant",
                    "content": turn.message
                })
            else:
                content = f"[{turn.speaker}]: {turn.message}"
                
                if messages and messages[-1]["role"] == "user":
                    messages[-1]["content"] += "\n\n" + content
                else:
                    messages.append({
                        "role": "user",
                        "content": content
                    })
        
        if not messages or messages[-1]["role"] == "assistant":
            messages.append({
                "role": "user",
                "content": "Please continue the discussion."
            })
        
        return messages
    
    def _should_conclude(self, current_turn: int, max_turns: int) -> bool:
        """Determine if conversation should conclude."""
        return current_turn >= max_turns * 0.9
    
    def _add_turn(self, speaker: str, message: str, session: NewsConversationSession) -> None:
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
            print(f"[{speaker}]:")
            print(message)
            print(f"{'='*70}\n")
        else:
            print(f"\r[{speaker}]: {message}\n")


# ============================================================================
# MAIN SYSTEM
# ============================================================================

class NewsDrivenChatbotSystem:
    """Main system orchestrating news-driven autonomous conversations."""
    
    def __init__(self, brave_api_key: str, anthropic_api_key: str):
        """Initialize the system with API keys."""
        self.news_service = NewsSearchService(brave_api_key)
        self.anthropic_client = Anthropic(api_key=anthropic_api_key)
        self.character_generator = CharacterGenerator()
        self.topic_generator = NewsBasedTopicGenerator(self.anthropic_client)
    
    def run_session(self, num_characters: Optional[int] = None,
                   num_turns: Optional[int] = None,
                   category: Optional[NewsCategory] = None) -> NewsConversationSession:
        """
        Run a complete news-driven conversation session.
        
        Args:
            num_characters: Number of characters (random if None)
            num_turns: Number of conversation turns (random if None)
            category: News category (random if None)
            
        Returns:
            Complete conversation session data
        """
        print("📰 News-Driven Autonomous Multi-Chatbot System")
        print("=" * 70)
        print("🎲 Fetching latest news and generating discussion...\n")
        
        # Determine parameters
        if num_characters is None:
            num_characters = random.randint(Config.MIN_CHARACTERS, Config.MAX_CHARACTERS)
        
        if num_turns is None:
            num_turns = random.randint(Config.MIN_CONVERSATION_TURNS, Config.MAX_CONVERSATION_TURNS)
        
        if category is None:
            category = random.choice(list(NewsCategory))
        
        # Fetch news
        print(f"📡 Selected News Category: {category.name}")
        articles = self.news_service.search_news(category, Config.NEWS_SEARCH_COUNT)
        
        if not articles:
            print("\n⚠️  No news articles found. Falling back to autonomous topic generation...")
            return self._run_fallback_session(num_characters, num_turns)
        
        # Select article
        print(f"\n🎯 Selecting random article from results...")
        article = ArticleSelector.select_random_article(articles, category.name)
        
        if not article:
            print("\n⚠️  Could not select valid article. Falling back...")
            return self._run_fallback_session(num_characters, num_turns)
        
        # Display article
        self._display_article(article)
        
        # Generate topic based on article
        print("\n💡 Generating discussion topic from article...")
        topic, topic_context = self.topic_generator.generate_topic(article)
        
        # Generate characters
        print(f"\n👥 Generating {num_characters} unique characters...")
        characters = self.character_generator.generate_multiple(num_characters)
        
        # Display character profiles
        self._display_character_profiles(characters)
        
        # Display topic
        self._display_topic(topic, topic_context)
        
        print(f"\n✅ Setup Complete!")
        print(f"   News Article: {article.title[:60]}...")
        print(f"   Characters: {num_characters}")
        print(f"   Max Turns: {num_turns}")
        print(f"\nStarting conversation in 3 seconds...\n")
        time.sleep(3)
        
        # Create orchestrator and run conversation
        orchestrator = NewsConversationOrchestrator(
            self.anthropic_client,
            characters,
            topic,
            topic_context,
            article
        )
        
        session = orchestrator.start_conversation(num_turns)
        
        # Display summary
        self._display_summary(session)
        
        # Save to file
        self._save_session(session)
        
        return session
    
    def _run_fallback_session(self, num_characters: int, num_turns: int):
        """Fallback to autonomous topic generation if news fetch fails."""
        # This would integrate with the original autonomous system
        # For now, raise an informative error
        raise RuntimeError(
            "News fetch failed and fallback not implemented. "
            "Please check your BRAVE_API_KEY or try again later."
        )
    
    def _display_article(self, article: NewsArticle) -> None:
        """Display selected news article."""
        print("\n" + "=" * 70)
        print("📰 SELECTED NEWS ARTICLE")
        print("=" * 70)
        print(f"Title: {article.title}")
        print(f"Source: {article.source}")
        print(f"Published: {article.published_date}")
        print(f"URL: {article.url}")
        print(f"\nSummary:")
        print(f"{article.description}")
        print("=" * 70)
    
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
    
    def _display_topic(self, topic: str, context: str) -> None:
        """Display generated discussion topic."""
        print("\n" + "=" * 70)
        print("DISCUSSION TOPIC")
        print("=" * 70)
        print(f"📌 {topic}")
        print(f"\n💡 Context: {context}")
        print("=" * 70)
    
    def _display_summary(self, session: NewsConversationSession) -> None:
        """Display conversation summary."""
        print("\n" + "=" * 70)
        print("✅ CONVERSATION COMPLETED")
        print("=" * 70)
        print(f"📰 Article: {session.news_article.title}")
        print(f"📊 Total turns: {len(session.turns)}")
        print(f"👥 Participants: {', '.join([c.name for c in session.characters])}")
        print(f"🕐 Started: {session.start_time}")
        print(f"🕐 Ended: {session.end_time}")
        print("=" * 70)
    
    def _save_session(self, session: NewsConversationSession) -> str:
        """Save conversation session to JSON file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"news_conversation_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(session.to_dict(), f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Conversation saved to: {filename}")
        return filename


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def load_api_keys() -> Tuple[str, str]:
    """Load API keys from environment."""
    load_dotenv()
    
    brave_key = os.getenv("BRAVE_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not brave_key:
        raise ValueError(
            "BRAVE_API_KEY not found!\n"
            "Please set your Brave Search API key in the .envrc file.\n"
            "Get your key at: https://brave.com/search/api/"
        )
    
    if not anthropic_key:
        raise ValueError(
            "ANTHROPIC_API_KEY not found!\n"
            "Please set your API key in the .envrc file."
        )
    
    return brave_key, anthropic_key


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main function to run the news-driven chatbot system."""
    try:
        # Load API keys
        brave_key, anthropic_key = load_api_keys()
        
        # Create and run system
        system = NewsDrivenChatbotSystem(brave_key, anthropic_key)
        
        # Run session with random parameters
        session = system.run_session()
        
        print("\n✨ Thank you for using the News-Driven Multi-Chatbot System!")
        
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
