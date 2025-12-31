"""
NLP Engine for Customer Service Chatbot
Handles intent recognition, entity extraction, and response generation
"""

import json
import random
import re
import os
from pathlib import Path
import nltk
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from nltk.corpus import stopwords
import string

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)
    
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)


class IntentClassifier:
    """Classifies user messages into predefined intents"""
    
    def __init__(self, intents_path: str):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        self.intents = self._load_intents(intents_path)
        self.word_patterns = self._build_word_patterns()
        
    def _load_intents(self, path: str) -> dict:
        """Load intents from JSON file"""
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _build_word_patterns(self) -> dict:
        """Build vocabulary from patterns"""
        word_patterns = {}
        for intent in self.intents['intents']:
            tag = intent['tag']
            words = []
            for pattern in intent['patterns']:
                # Tokenize and lemmatize
                tokens = word_tokenize(pattern.lower())
                lemmatized = [self.lemmatizer.lemmatize(w) for w in tokens 
                             if w not in string.punctuation]
                words.extend(lemmatized)
            word_patterns[tag] = list(set(words))
        return word_patterns
    
    def preprocess(self, text: str) -> list:
        """Preprocess text for classification"""
        # Tokenize
        tokens = word_tokenize(text.lower())
        # Remove punctuation and lemmatize
        processed = [self.lemmatizer.lemmatize(w) for w in tokens 
                    if w not in string.punctuation]
        return processed
    
    def classify(self, message: str) -> tuple:
        """Classify message intent and return (tag, confidence)"""
        processed = self.preprocess(message)
        scores = {}
        
        for tag, words in self.word_patterns.items():
            if not words:  # Skip empty patterns (like 'unknown')
                continue
            # Calculate matching score
            matches = sum(1 for w in processed if w in words)
            # Bonus for exact phrase matches
            message_lower = message.lower()
            for intent in self.intents['intents']:
                if intent['tag'] == tag:
                    for pattern in intent['patterns']:
                        if pattern.lower() in message_lower:
                            matches += 3  # Bonus for exact match
                        elif message_lower in pattern.lower():
                            matches += 2
            
            if matches > 0:
                # Normalize by pattern length
                scores[tag] = matches / max(len(words), 1)
        
        if not scores:
            return ('unknown', 0.0)
        
        # Get best match
        best_tag = max(scores, key=scores.get)
        confidence = min(scores[best_tag], 1.0)
        
        # If confidence is too low, return unknown
        if confidence < 0.1:
            return ('unknown', confidence)
        
        return (best_tag, confidence)


class EntityExtractor:
    """Extracts entities from user messages"""
    
    def __init__(self):
        self.patterns = {
            'order_id': r'#?\d{4,10}',
            'email': r'[\w\.-]+@[\w\.-]+\.\w+',
            'phone': r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            'product': r'(?:product|item)?\s*[A-Z]{2,3}-?\d{3,5}',
            'date': r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
        }
    
    def extract(self, message: str) -> dict:
        """Extract entities from message"""
        entities = {}
        
        for entity_type, pattern in self.patterns.items():
            matches = re.findall(pattern, message, re.IGNORECASE)
            if matches:
                entities[entity_type] = matches[0]
        
        return entities


class ResponseGenerator:
    """Generates responses based on intent and entities"""
    
    def __init__(self, intents: dict):
        self.intents = intents
        self.context = {}
    
    def get_intent_data(self, tag: str) -> dict:
        """Get intent data by tag"""
        for intent in self.intents['intents']:
            if intent['tag'] == tag:
                return intent
        return None
    
    def generate(self, intent_tag: str, entities: dict = None, 
                 confidence: float = 1.0) -> str:
        """Generate response for given intent"""
        intent_data = self.get_intent_data(intent_tag)
        
        if not intent_data:
            intent_data = self.get_intent_data('unknown')
        
        # Select random response
        response = random.choice(intent_data['responses'])
        
        # Fill in entities if present
        if entities:
            if 'order_id' in entities:
                order_id = entities['order_id'].replace('#', '')
                response = response.replace('{order_id}', order_id)
        
        return response


class ConversationManager:
    """Manages conversation state and context"""
    
    def __init__(self):
        self.history = []
        self.context = {}
        self.user_info = {}
    
    def add_message(self, role: str, content: str):
        """Add message to history"""
        self.history.append({
            'role': role,
            'content': content
        })
    
    def get_history(self) -> list:
        """Get conversation history"""
        return self.history
    
    def set_context(self, key: str, value: any):
        """Set context value"""
        self.context[key] = value
    
    def get_context(self, key: str) -> any:
        """Get context value"""
        return self.context.get(key)
    
    def clear(self):
        """Clear conversation"""
        self.history = []
        self.context = {}


class ChatBot:
    """Main chatbot class that orchestrates NLP components"""
    
    def __init__(self, intents_path: str):
        self.classifier = IntentClassifier(intents_path)
        self.extractor = EntityExtractor()
        self.generator = ResponseGenerator(self.classifier.intents)
        self.conversation = ConversationManager()
        
    def process_message(self, message: str) -> dict:
        """Process user message and return response"""
        # Add to history
        self.conversation.add_message('user', message)
        
        # Classify intent
        intent_tag, confidence = self.classifier.classify(message)
        
        # Extract entities
        entities = self.extractor.extract(message)
        
        # Generate response
        response = self.generator.generate(intent_tag, entities, confidence)
        
        # Add response to history
        self.conversation.add_message('bot', response)
        
        return {
            'response': response,
            'intent': intent_tag,
            'confidence': round(confidence, 2),
            'entities': entities
        }
    
    def get_history(self) -> list:
        """Get conversation history"""
        return self.conversation.get_history()
    
    def clear_conversation(self):
        """Clear conversation history"""
        self.conversation.clear()


# Factory function to create chatbot instance
def create_chatbot() -> ChatBot:
    """Create and return a ChatBot instance"""
    # Get the directory of this script
    base_dir = Path(__file__).parent.parent
    intents_path = base_dir / 'data' / 'intents.json'
    return ChatBot(str(intents_path))


if __name__ == '__main__':
    # Test the chatbot
    bot = create_chatbot()
    
    test_messages = [
        "Hello!",
        "Where is my order #12345?",
        "I want to return a product",
        "What are your shipping options?",
        "Thanks for the help!",
        "Goodbye"
    ]
    
    print("=" * 50)
    print("NLP Engine Test")
    print("=" * 50)
    
    for msg in test_messages:
        result = bot.process_message(msg)
        print(f"\nUser: {msg}")
        print(f"Intent: {result['intent']} (confidence: {result['confidence']})")
        print(f"Bot: {result['response']}")
        print("-" * 40)
