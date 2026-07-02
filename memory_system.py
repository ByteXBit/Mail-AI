"""Memory system for storing and retrieving email preferences."""

import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from models import MemoryEntry, EmailMessage, HumanFeedback


class MemorySystem:
    """Memory system for storing and retrieving email preferences."""
    
    def __init__(self, memory_file: str = "memory.json"):
        self.memory_file = memory_file
        self.memory_entries: List[MemoryEntry] = []
        self.load_memory()
    
    def load_memory(self) -> None:
        """Load memory entries from file."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.memory_entries = [
                        MemoryEntry(**entry) for entry in data.get('entries', [])
                    ]
            except (json.JSONDecodeError, KeyError, TypeError) as e:
                print(f"Error loading memory: {e}")
                # Try to backup corrupted file
                try:
                    backup_file = f"{self.memory_file}.backup"
                    with open(backup_file, 'w') as backup:
                        backup.write(f"Corrupted memory file backup - {datetime.now().isoformat()}")
                except:
                    pass
                self.memory_entries = []
        else:
            self.memory_entries = []
    
    def save_memory(self) -> None:
        """Save memory entries to file."""
        try:
            data = {
                'entries': [entry.dict() for entry in self.memory_entries],
                'last_updated': datetime.now().isoformat()
            }
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        except Exception as e:
            print(f"Error saving memory: {e}")
    
    def add_memory_entry(self, entry: MemoryEntry) -> None:
        """Add a new memory entry."""
        self.memory_entries.append(entry)
        self.save_memory()
    
    def get_relevant_memories(self, email: EmailMessage, limit: int = 5) -> List[MemoryEntry]:
        """Get relevant memory entries for an email."""
        # Simple keyword-based relevance for now
        email_text = f"{email.subject} {email.body}".lower()
        
        relevant_entries = []
        for entry in self.memory_entries:
            # Check if context keywords match email content
            context_words = entry.context.lower().split()
            email_words = email_text.split()
            
            # Simple overlap scoring
            overlap = len(set(context_words) & set(email_words))
            if overlap > 0:
                entry_copy = entry.copy()
                entry_copy.confidence = min(entry.confidence + (overlap / len(context_words)) * 0.1, 1.0)
                relevant_entries.append(entry_copy)
        
        # Sort by confidence and recency
        relevant_entries.sort(
            key=lambda x: (x.confidence, x.created_at), 
            reverse=True
        )
        
        return relevant_entries[:limit]
    
    def update_from_feedback(self, feedback: HumanFeedback, original_email: EmailMessage) -> None:
        """Update memory based on human feedback."""
        if feedback.approved:
            # Extract positive preferences
            context = f"Subject: {original_email.subject}, Content: {original_email.body[:200]}..."
            preference = f"Approved response style for emails about: {original_email.subject}"
            
            entry = MemoryEntry(
                context=context,
                preference=preference,
                confidence=0.8,
                source="human_feedback"
            )
            self.add_memory_entry(entry)
        
        if feedback.edits:
            # Extract specific preferences from edits
            context = f"Subject: {original_email.subject}, Content: {original_email.body[:200]}..."
            preference = f"Human edits suggest: {feedback.edits[:100]}..."
            
            entry = MemoryEntry(
                context=context,
                preference=preference,
                confidence=0.9,
                source="human_edits"
            )
            self.add_memory_entry(entry)
        
        if feedback.feedback_notes:
            # Extract general preferences from notes
            context = f"General feedback for email responses"
            preference = f"Feedback notes: {feedback.feedback_notes[:100]}..."
            
            entry = MemoryEntry(
                context=context,
                preference=preference,
                confidence=0.7,
                source="feedback_notes"
            )
            self.add_memory_entry(entry)
    
    def get_memory_summary(self) -> Dict[str, Any]:
        """Get a summary of memory entries."""
        if not self.memory_entries:
            return {
                "total_entries": 0, 
                "recent_entries": 0,
                "avg_confidence": 0.0,
                "sources": [],
                "message": "No memory entries yet"
            }
        
        recent_cutoff = datetime.now() - timedelta(days=30)
        recent_entries = [
            entry for entry in self.memory_entries 
            if entry.created_at > recent_cutoff
        ]
        
        avg_confidence = sum(entry.confidence for entry in self.memory_entries) / len(self.memory_entries)
        
        return {
            "total_entries": len(self.memory_entries),
            "recent_entries": len(recent_entries),
            "sources": list(set(entry.source for entry in self.memory_entries)),
            "avg_confidence": avg_confidence,
            "message": f"Memory system active with {len(self.memory_entries)} entries"
        }
