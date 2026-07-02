"""Email agent for drafting responses using LangChain and OpenAI."""

import os
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from langchain.prompts import ChatPromptTemplate
from models import EmailMessage, EmailResponse, MemoryEntry, AgentState
from memory_system import MemorySystem


class EmailAgent:
    """Email agent for drafting responses."""
    
    def __init__(self, memory_system: MemorySystem):
        self.memory_system = memory_system
        
        # Only initialize LLM if API key is available
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.llm = ChatOpenAI(
                model="gpt-4",
                temperature=0.7,
                api_key=api_key
            )
        else:
            self.llm = None
            print("⚠️  Warning: OPENAI_API_KEY not set. Using fallback responses.")
        
        self.setup_prompts()
    
    def setup_prompts(self) -> None:
        """Set up prompt templates."""
        self.system_prompt = """You are an AI email assistant that drafts professional email responses. 
        You should:
        1. Be polite and professional
        2. Address the sender's concerns directly
        3. Use appropriate tone based on the email content
        4. Keep responses concise but complete
        5. Learn from previous feedback to improve responses
        
        Use the provided memory context to inform your response style and preferences."""
        
        self.response_prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", """Original Email:
From: {sender}
Subject: {subject}
Body: {body}

Memory Context (learned preferences):
{memory_context}

Please draft a professional response to this email. Consider the learned preferences from memory when crafting your response.""")
        ])
    
    def draft_response(self, email: EmailMessage) -> EmailResponse:
        """Draft a response to an email."""
        try:
            # Get relevant memory entries
            memory_entries = self.memory_system.get_relevant_memories(email)
            memory_context = self._format_memory_context(memory_entries)
            
            # Generate response using LLM if available
            if self.llm:
                messages = self.response_prompt.format_messages(
                    sender=email.sender,
                    subject=email.subject,
                    body=email.body,
                    memory_context=memory_context
                )
                
                response = self.llm.invoke(messages)
                response_content = response.content
            else:
                # Use fallback response when no LLM available
                response_content = self._generate_fallback_response(email)
            
            # Calculate confidence score (simplified)
            confidence_score = self._calculate_confidence(email, response_content, memory_entries)
            
            # Generate reasoning
            reasoning = self._generate_reasoning(email, response_content, memory_entries)
            
            return EmailResponse(
                original_message=email,
                draft_response=response_content,
                confidence_score=confidence_score,
                reasoning=reasoning
            )
            
        except Exception as e:
            # Return a basic response if LLM fails
            return EmailResponse(
                original_message=email,
                draft_response=f"Thank you for your email. I have received your message regarding '{email.subject}' and will respond appropriately.",
                confidence_score=0.3,
                reasoning=f"Fallback response due to error: {str(e)}"
            )
    
    def _format_memory_context(self, memory_entries: List[MemoryEntry]) -> str:
        """Format memory entries for prompt context."""
        if not memory_entries:
            return "No relevant memory entries found."
        
        context_parts = []
        for entry in memory_entries:
            context_parts.append(
                f"- {entry.preference} (confidence: {entry.confidence:.2f}, source: {entry.source})"
            )
        
        return "\\n".join(context_parts)
    
    def _calculate_confidence(self, email: EmailMessage, response: str, memory_entries: List[MemoryEntry]) -> float:
        """Calculate confidence score for the response."""
        base_confidence = 0.7
        
        # Increase confidence if we have relevant memory
        if memory_entries:
            avg_memory_confidence = sum(entry.confidence for entry in memory_entries) / len(memory_entries)
            base_confidence += avg_memory_confidence * 0.2
        
        # Adjust based on response length and completeness
        if len(response) > 100:
            base_confidence += 0.1
        
        # Check for key response elements
        if any(word in response.lower() for word in ['thank', 'appreciate', 'regards']):
            base_confidence += 0.05
        
        return min(base_confidence, 1.0)
    
    def _generate_reasoning(self, email: EmailMessage, response: str, memory_entries: List[MemoryEntry]) -> str:
        """Generate reasoning for the response."""
        reasoning_parts = []
        
        # Analyze email content
        if 'urgent' in email.body.lower() or 'asap' in email.body.lower():
            reasoning_parts.append("Identified urgent tone in original email")
        
        if 'question' in email.body.lower() or '?' in email.body:
            reasoning_parts.append("Detected questions requiring specific answers")
        
        # Consider memory context
        if memory_entries:
            reasoning_parts.append(f"Applied {len(memory_entries)} relevant memory entries")
        
        # Response characteristics
        if len(response) > 200:
            reasoning_parts.append("Generated comprehensive response")
        else:
            reasoning_parts.append("Generated concise response")
        
        return "; ".join(reasoning_parts) if reasoning_parts else "Standard response generated"

    def _generate_fallback_response(self, email: EmailMessage) -> str:
        """Generate a fallback response when LLM is not available."""
        # Simple template-based responses
        if "meeting" in email.subject.lower() or "meeting" in email.body.lower():
            return f"Thank you for your email regarding the meeting request. I have received your message and will review the details. I'll get back to you shortly with my availability. Best regards."
        
        elif "urgent" in email.body.lower() or "asap" in email.body.lower():
            return f"Thank you for your urgent email. I understand the importance of this matter and will prioritize your request. I'll respond as soon as possible. Best regards."
        
        elif "?" in email.body or "question" in email.body.lower():
            return f"Thank you for your email with questions. I have received your message and will provide detailed answers to your inquiries. I'll respond shortly. Best regards."
        
        else:
            return f"Thank you for your email regarding '{email.subject}'. I have received your message and will respond appropriately. Best regards."
