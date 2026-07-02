# Email Response LangGraph System

A comprehensive email response system built with LangGraph that implements a human-in-the-loop workflow for drafting, reviewing, and sending email responses with continuous learning capabilities.

## 🏗️ Architecture

The system follows the workflow diagram with these key components:

- **Agent (LangGraph)**: AI-powered email response drafting
- **Memory**: Persistent storage for learned preferences
- **Interrupt**: Human review checkpoint
- **Human Feedback**: Review and approval system
- **Memory Updating**: Learning from feedback
- **Testing (LangSmith)**: Performance evaluation

## 📁 Project Structure

```
├── models.py              # Data models and schemas
├── memory_system.py       # Memory management system
├── email_agent.py         # AI email agent
├── testing_system.py      # LangSmith integration
├── email_graph.py         # Main LangGraph workflow
├── demo.py               # Demo and examples
├── requirements.txt      # Dependencies
└── README.md            # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Copy `env_example.txt` to `.env` and fill in your API keys:

```bash
# OpenAI API Key (required for AI responses)
OPENAI_API_KEY=your_openai_api_key_here

# LangSmith API Key (optional, for testing)
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=email-agent-project

# Email Service Configuration (optional)
EMAIL_SERVICE_API_KEY=your_email_service_key_here
```

### 3. Run the Demo

```bash
python demo.py
```

## 🔧 Usage

### Basic Usage

```python
from models import EmailMessage
from email_graph import EmailResponseGraph

# Initialize the system
email_system = EmailResponseGraph()

# Create an email message
email = EmailMessage(
    sender="client@example.com",
    recipient="support@company.com",
    subject="Support Request",
    body="I need help with my account."
)

# Process the email through the workflow
result = email_system.process_email(email)

# Check results
if result.error_message:
    print(f"Error: {result.error_message}")
else:
    print(f"Status: {result.workflow_status}")
    print(f"Response: {result.response_draft.draft_response}")
```

### Workflow Steps

1. **Agent Node**: Drafts email response using AI
2. **Interrupt Node**: Pauses for human review
3. **Human Feedback Node**: Collects approval/edits
4. **Memory Update Node**: Learns from feedback
5. **Testing Node**: Evaluates response quality
6. **Send Email Node**: Sends approved response

## 🧠 Memory System

The system learns from human feedback and stores preferences:

- **Context-based learning**: Associates preferences with email content
- **Confidence scoring**: Tracks reliability of learned preferences
- **Source tracking**: Identifies where preferences came from
- **Persistent storage**: Saves preferences between sessions

## 🧪 Testing Integration

Integrated with LangSmith for performance evaluation:

- **Response length testing**: Ensures appropriate email length
- **Professional tone testing**: Validates communication style
- **Completeness testing**: Checks if all questions are addressed
- **Memory usage testing**: Evaluates preference application

## 🔄 Human-in-the-Loop

The system implements a human-in-the-loop workflow:

1. AI drafts initial response
2. Human reviews and provides feedback
3. System learns from feedback
4. Future responses improve based on learned preferences

## 📊 Monitoring

Track system performance:

```python
# Get system status
status = email_system.get_workflow_status()
print(f"Memory entries: {status['memory_system']['total_entries']}")
print(f"Average confidence: {status['memory_system']['avg_confidence']}")
```

## 🛠️ Customization

### Custom Email Agent

Extend the `EmailAgent` class to customize response generation:

```python
class CustomEmailAgent(EmailAgent):
    def draft_response(self, email: EmailMessage) -> EmailResponse:
        # Custom logic here
        return super().draft_response(email)
```

### Custom Memory System

Implement custom memory storage:

```python
class CustomMemorySystem(MemorySystem):
    def add_memory_entry(self, entry: MemoryEntry) -> None:
        # Custom storage logic
        super().add_memory_entry(entry)
```

### Custom Testing

Add custom tests to the testing system:

```python
class CustomTestingSystem(TestingSystem):
    def _test_custom_metric(self, response: EmailResponse) -> Dict[str, Any]:
        # Custom test logic
        return {"score": 0.8, "status": "pass"}
```

## 🔒 Security Considerations

- Store API keys securely in environment variables
- Validate email content to prevent injection attacks
- Implement rate limiting for production use
- Consider data privacy regulations (GDPR, etc.)

## 🚀 Production Deployment

For production deployment:

1. **Environment Setup**: Use proper environment management
2. **Database**: Replace file-based memory with a database
3. **Email Service**: Integrate with a real email service
4. **Monitoring**: Add comprehensive logging and monitoring
5. **Scaling**: Consider horizontal scaling for high volume

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For questions and support:

- Create an issue in the repository
- Check the documentation
- Review the demo examples

## 🔮 Future Enhancements

- **Multi-language support**: Handle emails in different languages
- **Advanced memory**: Implement semantic memory search
- **Real-time collaboration**: Multiple reviewers
- **Analytics dashboard**: Visualize system performance
- **Integration APIs**: Connect with popular email services
