"""Demo script for the email response LangGraph system."""

import os
from datetime import datetime
from models import EmailMessage
from email_graph import EmailResponseGraph


def main():
    """Run the email response system demo."""
    print("🚀 Email Response LangGraph System Demo")
    print("=" * 50)
    
    # Check environment variables
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Warning: OPENAI_API_KEY not set. Using fallback responses.")
    
    # Initialize the system
    email_system = EmailResponseGraph()
    
    # Demo emails
    demo_emails = [
        EmailMessage(
            sender="john.doe@company.com",
            recipient="assistant@company.com",
            subject="Meeting Request",
            body="Hi, I would like to schedule a meeting to discuss the Q4 project timeline. Are you available next Tuesday at 2 PM?"
        ),
        EmailMessage(
            sender="sarah.smith@client.com",
            recipient="support@company.com",
            subject="Urgent: System Issue",
            body="Hello, we're experiencing a critical issue with our system. The login functionality is not working. Can you please help us resolve this ASAP?"
        ),
        EmailMessage(
            sender="mike.wilson@partner.com",
            recipient="business@company.com",
            subject="Partnership Proposal",
            body="Good morning, I hope this email finds you well. We would like to propose a partnership opportunity between our companies. Would you be interested in discussing this further?"
        )
    ]
    
    # Process each email
    for i, email in enumerate(demo_emails, 1):
        print(f"\\n📧 Processing Email {i}: {email.subject}")
        print("-" * 30)
        
        # Process the email through the workflow
        result = email_system.process_email(email)
        
        # Display results
        if result.error_message:
            print(f"❌ Error: {result.error_message}")
        else:
            print(f"✅ Workflow completed successfully!")
            print(f"Status: {result.workflow_status}")
            
            if result.response_draft:
                print(f"Confidence Score: {result.response_draft.confidence_score:.2f}")
                print(f"Final Status: {result.response_draft.status}")
            
            if result.test_results:
                print(f"Test Score: {result.test_results.get('overall_score', 0):.2f}")
        
        print("\\n" + "=" * 50)
    
    # Display system status
    print("\\n📊 System Status:")
    status = email_system.get_workflow_status()
    print(f"Memory Entries: {status['memory_system']['total_entries']}")
    print(f"Recent Entries: {status['memory_system']['recent_entries']}")
    print(f"Average Confidence: {status['memory_system']['avg_confidence']:.2f}")
    
    print("\\n🎉 Demo completed!")


def interactive_demo():
    """Interactive demo where user can input custom emails."""
    print("\\n🎮 Interactive Email Response Demo")
    print("=" * 40)
    
    email_system = EmailResponseGraph()
    
    while True:
        print("\\nEnter email details (or 'quit' to exit):")
        
        sender = input("Sender email: ").strip()
        if sender.lower() == 'quit':
            break
        
        subject = input("Subject: ").strip()
        if subject.lower() == 'quit':
            break
        
        print("Body (press Enter twice to finish):")
        body_lines = []
        while True:
            line = input()
            if line == "" and body_lines and body_lines[-1] == "":
                break
            body_lines.append(line)
        
        body = "\\n".join(body_lines[:-1])  # Remove the last empty line
        
        if not sender or not subject or not body:
            print("❌ Please provide all email details.")
            continue
        
        # Create email message
        email = EmailMessage(
            sender=sender,
            recipient="assistant@company.com",
            subject=subject,
            body=body
        )
        
        # Process email
        print("\\n🔄 Processing email...")
        result = email_system.process_email(email)
        
        if result.error_message:
            print(f"❌ Error: {result.error_message}")
        else:
            print(f"✅ Email processed successfully!")
            print(f"Status: {result.workflow_status}")
    
    print("\\n👋 Goodbye!")


if __name__ == "__main__":
    # Run the main demo
    main()
    
    # Ask if user wants to try interactive mode
    print("\\n" + "=" * 50)
    response = input("Would you like to try the interactive demo? (y/n): ").strip().lower()
    if response in ['y', 'yes']:
        interactive_demo()
