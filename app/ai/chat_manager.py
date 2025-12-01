from app.wallet.aptos_wallet import AptosWalletManager
import logging
import os
from app.config import settings

logger = logging.getLogger(__name__)

class AIChatManager:
    def __init__(self):
        # Lazily initialize Groq client so missing API key doesn't break the app
        self.client = None
        self.memory = {}  # Simple in-memory storage for chat history

    async def process_message(self, user_id: str, message: str, context: dict = None) -> str:
        """Process user message and return AI response"""
        try:
            agent_type = context.get("agent_type", "general") if context else "general"

            # Get chat history
            history = self.memory.get(user_id, [])

            # Create system prompt based on agent type
            system_prompt = self._get_system_prompt(agent_type)

            # Prepare messages for Groq
            messages = [{"role": "system", "content": system_prompt}]

            # Add recent history (last 10 messages)
            for msg in history[-10:]:
                messages.append({"role": "user", "content": msg["user"]})
                messages.append({"role": "assistant", "content": msg["assistant"]})

            # Add current message
            messages.append({"role": "user", "content": message})

            # Initialize client lazily
            if self.client is None:
                try:
                    api_key = getattr(settings, "GROQ_API_KEY", os.environ.get("GROQ_API_KEY", ""))
                    if not api_key:
                        logger.warning("GROQ_API_KEY not set; returning fallback AI response")
                        ai_response = "AI service not configured; please try again later."
                        # store minimal conversation and return
                        if user_id not in self.memory:
                            self.memory[user_id] = []
                        self.memory[user_id].append({"user": message, "assistant": ai_response, "timestamp": "now"})
                        return ai_response

                    from groq import Groq
                    self.client = Groq(api_key=api_key)
                except Exception as e:
                    logger.error(f"Failed to initialize Groq client: {str(e)}")
                    ai_response = "AI service temporarily unavailable"
                    if user_id not in self.memory:
                        self.memory[user_id] = []
                    self.memory[user_id].append({"user": message, "assistant": ai_response, "timestamp": "now"})
                    return ai_response

            # Call Groq API
            response = self.client.chat.completions.create(
                model="mixtral-8x7b-32768",
                messages=messages,
                max_tokens=1000,
                temperature=0.7
            )

            ai_response = response.choices[0].message.content

            # Store in memory
            if user_id not in self.memory:
                self.memory[user_id] = []
            self.memory[user_id].append({
                "user": message,
                "assistant": ai_response,
                "timestamp": "now"
            })

            return ai_response

        except Exception as e:
            logger.error(f"AI processing error: {str(e)}")
            return "I'm sorry, I'm having trouble processing your request right now. Please try again later."

    def clear_memory(self, user_id: str):
        """Clear chat history for user"""
        if user_id in self.memory:
            self.memory[user_id] = []

    def get_agent_suggestions(self) -> list:
        """Get available AI agents"""
        return [
            {
                "type": "general",
                "name": "General Assistant",
                "description": "Help with general Aptos and crypto questions"
            },
            {
                "type": "budget",
                "name": "Budget Advisor",
                "description": "Help with transaction planning and budgeting"
            },
            {
                "type": "security",
                "name": "Security Advisor",
                "description": "Security best practices and wallet management"
            }
        ]

    def _get_system_prompt(self, agent_type: str) -> str:
        """Get system prompt based on agent type"""
        base_prompt = """You are an AI assistant for Aptos Pay, a decentralized payment application on the Aptos blockchain.

Key features of Aptos Pay:
- Send and receive APT cryptocurrency
- Fee-back rewards system
- Secure wallet management
- Transaction history tracking
- AI-powered assistance

Always be helpful, accurate, and promote safe crypto practices."""

        if agent_type == "budget":
            return base_prompt + """

You are a budget advisor. Focus on:
- Transaction fee analysis
- Budget planning for crypto transactions
- Fee-back rewards optimization
- Cost-effective transaction strategies"""
        elif agent_type == "security":
            return base_prompt + """

You are a security advisor. Focus on:
- Wallet security best practices
- Private key protection
- Phishing prevention
- Safe transaction verification
- Recovery options"""
        else:
            return base_prompt + """

You are a general assistant. Help users with:
- Basic Aptos blockchain concepts
- How to use Aptos Pay features
- Transaction explanations
- General crypto education"""
