"""Main LangGraph workflow for email response system."""

from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from models import AgentState, EmailMessage, EmailResponse, HumanFeedback, EmailStatus
from email_agent import EmailAgent
from memory_system import MemorySystem
from testing_system import TestingSystem


class EmailResponseGraph:
    """Main LangGraph workflow for email response system."""
    
    def __init__(self):
        self.memory_system = MemorySystem()
        self.email_agent = EmailAgent(self.memory_system)
        self.testing_system = TestingSystem()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._agent_node)
        workflow.add_node("interrupt", self._interrupt_node)
        workflow.add_node("human_feedback", self._human_feedback_node)
        workflow.add_node("memory_update", self._memory_update_node)
        workflow.add_node("testing", self._testing_node)
        workflow.add_node("send_email", self._send_email_node)
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add edges
        workflow.add_edge("agent", "interrupt")
        workflow.add_edge("interrupt", "human_feedback")
        workflow.add_edge("human_feedback", "memory_update")
        workflow.add_edge("memory_update", "testing")
        workflow.add_edge("testing", "send_email")
        workflow.add_edge("send_email", END)
        
        # Compile graph without checkpointer for demo
        return workflow.compile()
    
    def _agent_node(self, state: AgentState) -> AgentState:
        """Agent node: Draft email response."""
        try:
            if not state.email_input:
                state.error_message = "No email input provided"
                return state
            
            # Draft response using the email agent
            response_draft = self.email_agent.draft_response(state.email_input)
            state.response_draft = response_draft
            state.workflow_status = "response_drafted"
            
            print(f"Agent drafted response with confidence: {response_draft.confidence_score:.2f}")
            
        except Exception as e:
            state.error_message = f"Error in agent node: {str(e)}"
            state.workflow_status = "error"
        
        return state
    
    def _interrupt_node(self, state: AgentState) -> AgentState:
        """Interrupt node: Pause for human review."""
        try:
            if not state.response_draft:
                state.error_message = "No response draft to review"
                return state
            
            # Set status to pending review
            state.response_draft.status = EmailStatus.PENDING_REVIEW
            state.workflow_status = "pending_human_review"
            
            print("\\n" + "="*50)
            print("EMAIL RESPONSE DRAFT - PENDING HUMAN REVIEW")
            print("="*50)
            print(f"Original Email:")
            print(f"From: {state.response_draft.original_message.sender}")
            print(f"Subject: {state.response_draft.original_message.subject}")
            print(f"Body: {state.response_draft.original_message.body}")
            print("\\n" + "-"*30)
            print(f"Drafted Response:")
            print(f"{state.response_draft.draft_response}")
            print("\\n" + "-"*30)
            print(f"Confidence Score: {state.response_draft.confidence_score:.2f}")
            print(f"Reasoning: {state.response_draft.reasoning}")
            print("="*50)
            
        except Exception as e:
            state.error_message = f"Error in interrupt node: {str(e)}"
            state.workflow_status = "error"
        
        return state
    
    def _human_feedback_node(self, state: AgentState) -> AgentState:
        """Human feedback node: Collect human review."""
        try:
            if not state.response_draft:
                state.error_message = "No response draft for feedback"
                return state
            
            # Simulate human feedback collection
            # In a real implementation, this would wait for actual human input
            feedback = self._collect_human_feedback(state.response_draft)
            state.human_feedback = feedback
            state.workflow_status = "feedback_collected"
            
            print(f"\\nHuman feedback collected: {'Approved' if feedback.approved else 'Rejected'}")
            if feedback.edits:
                print(f"Edits provided: {feedback.edits}")
            if feedback.feedback_notes:
                print(f"Feedback notes: {feedback.feedback_notes}")
            
        except Exception as e:
            state.error_message = f"Error in human feedback node: {str(e)}"
            state.workflow_status = "error"
        
        return state
    
    def _memory_update_node(self, state: AgentState) -> AgentState:
        """Memory update node: Learn from human feedback."""
        try:
            if not state.human_feedback or not state.response_draft:
                state.error_message = "No feedback or response draft for memory update"
                return state
            
            # Update memory based on human feedback
            self.memory_system.update_from_feedback(
                state.human_feedback, 
                state.response_draft.original_message
            )
            
            # Get updated memory context
            state.memory_context = self.memory_system.get_relevant_memories(
                state.response_draft.original_message
            )
            
            state.workflow_status = "memory_updated"
            
            print(f"Memory updated with {len(state.memory_context)} relevant entries")
            
        except Exception as e:
            state.error_message = f"Error in memory update node: {str(e)}"
            state.workflow_status = "error"
        
        return state
    
    def _testing_node(self, state: AgentState) -> AgentState:
        """Testing node: Run tests on the response."""
        try:
            if not state.response_draft:
                state.error_message = "No response draft for testing"
                return state
            
            # Run tests
            test_results = self.testing_system.run_response_tests(state.response_draft)
            state.test_results = test_results
            state.workflow_status = "testing_completed"
            
            print(f"\\nTesting completed. Overall score: {test_results.get('overall_score', 0):.2f}")
            
        except Exception as e:
            state.error_message = f"Error in testing node: {str(e)}"
            state.workflow_status = "error"
        
        return state
    
    def _send_email_node(self, state: AgentState) -> AgentState:
        """Send email node: Send the approved email."""
        try:
            if not state.human_feedback or not state.human_feedback.approved:
                state.error_message = "Email not approved for sending"
                return state
            
            if not state.response_draft:
                state.error_message = "No response draft to send"
                return state
            
            # Apply human edits if provided
            final_response = state.response_draft.draft_response
            if state.human_feedback.edits:
                final_response = state.human_feedback.edits
            
            # Simulate sending email
            success = self._send_email(
                state.response_draft.original_message.sender,
                final_response,
                state.response_draft.original_message.subject
            )
            
            if success:
                state.response_draft.status = EmailStatus.SENT
                state.workflow_status = "email_sent"
                print("\\n✅ Email sent successfully!")
            else:
                state.error_message = "Failed to send email"
                state.workflow_status = "send_failed"
            
        except Exception as e:
            state.error_message = f"Error in send email node: {str(e)}"
            state.workflow_status = "error"
        
        return state
    
    # def _collect_human_feedback(self, response: EmailResponse) -> HumanFeedback:
    #     """Collect human feedback (simulated)."""
    #     # In a real implementation, this would wait for actual human input
    #     # For demo purposes, we'll simulate approval with some edits
        
    #     import random
        
    #     # Simulate different feedback scenarios
    #     scenarios = [
    #         {"approved": True, "edits": None, "notes": "Good response, no changes needed"},
    #         {"approved": True, "edits": "Thank you for your email. I appreciate your message and will respond accordingly. Best regards.", "notes": "Minor tone adjustment"},
    #         {"approved": False, "edits": None, "notes": "Response too generic, needs more specific information"},
    #         {"approved": True, "edits": None, "notes": "Perfect response, matches our communication style"}
    #     ]
        
    #     scenario = random.choice(scenarios)
        
    #     return HumanFeedback(
    #         response_id=str(id(response)),
    #         approved=scenario["approved"],
    #         edits=scenario["edits"],
    #         feedback_notes=scenario["notes"],
    #         reviewer="Demo Reviewer"
    #     )
    def _collect_human_feedback(self, response: EmailResponse) -> HumanFeedback:
        print("\n--- HUMAN REVIEW ---")
        print("Draft:\n", response.draft_response)
        approved_input = input("Approve? (y/n): ").strip().lower()
        approved = approved_input in ["y", "yes"]

        edits = None
        if not approved:
            edits = input("Provide corrected response (or leave blank): ").strip() or None

        notes = input("Any feedback notes? (optional): ").strip() or None

        return HumanFeedback(
            response_id=str(id(response)),
            approved=approved,
            edits=edits,
            feedback_notes=notes,
            reviewer="CLI Reviewer",
        )
    def _send_email(self, recipient: str, content: str, subject: str) -> bool:
        """Send email (simulated)."""
        # In a real implementation, this would integrate with an email service
        print(f"\\n📧 Sending email to: {recipient}")
        print(f"Subject: Re: {subject}")
        print(f"Content: {content}")
        print("\\n[Email service integration would happen here]")
        
        # Simulate success/failure
        import random
        return random.choice([True, True, True, False])  # 75% success rate
    
    def process_email(self, email: EmailMessage) -> AgentState:
        """Process an email through the workflow."""
        initial_state = AgentState(email_input=email)
        
        try:
            # Run the workflow with a simple thread_id
            config = {"configurable": {"thread_id": f"email_{id(email)}"}}
            result = self.graph.invoke(initial_state, config=config)
            
            # Ensure result is AgentState
            if isinstance(result, dict):
                # Convert dict to AgentState if needed
                return AgentState(**result)
            elif isinstance(result, AgentState):
                return result
            else:
                # Fallback: return the initial state with error
                initial_state.error_message = f"Unexpected result type: {type(result)}"
                initial_state.workflow_status = "error"
                return initial_state
                
        except Exception as e:
            initial_state.error_message = f"Workflow error: {str(e)}"
            initial_state.workflow_status = "error"
            return initial_state
    
    def get_workflow_status(self) -> Dict[str, Any]:
        """Get current workflow status and statistics."""
        memory_summary = self.memory_system.get_memory_summary()
        test_summary = self.testing_system.get_test_summary()
        
        return {
            "memory_system": memory_summary,
            "testing_system": test_summary,
            "workflow_nodes": [
                "agent", "interrupt", "human_feedback", 
                "memory_update", "testing", "send_email"
            ]
        }
