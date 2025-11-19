# Post-Conversation Analysis System

A Django REST Framework application that performs automated post-conversation analysis on chat messages between AI agents and human users. The system analyzes conversations across 10+ parameters and stores results in a PostgreSQL database.

## Features

- **Comprehensive Analysis**: Evaluates conversations across 10+ metrics including clarity, relevance, sentiment, empathy, resolution, and more
- **REST API**: Three main endpoints for creating conversations, triggering analysis, and retrieving reports
- **Automated Analysis**: Daily cron job that automatically analyzes new conversations at midnight
- **PostgreSQL Database**: Robust data storage with PostgreSQL integration
- **Detailed Metrics**: 
  - Conversation Quality: Clarity, Relevance, Accuracy, Completeness
  - Interaction Metrics: Sentiment, Empathy, Response Time
  - Resolution Metrics: Resolution Status, Escalation Needs
  - AI Operations: Fallback Frequency
  - Overall: User Satisfaction Score

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL database

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd <repository-directory>
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
# Create a .env file with the following:
PGDATABASE=your_database_name
PGUSER=your_database_user
PGPASSWORD=your_database_password
PGHOST=your_database_host
PGPORT=your_database_port
```

4. Run database migrations:
```bash
python manage.py migrate
```

5. Start the development server:
```bash
python manage.py runserver 0.0.0.0:5000
```

The API will be available at `http://localhost:5000/api/`

## API Documentation

### 1. Create Conversation

**Endpoint**: `POST /api/conversations/`

**Description**: Upload a new conversation with chat messages

**Request Body**:
```json
{
  "title": "Customer Support Chat",
  "messages": [
    {
      "sender": "user",
      "message": "Hi, I need help with my order."
    },
    {
      "sender": "ai",
      "message": "Sure, can you please share your order ID?"
    },
    {
      "sender": "user",
      "message": "It's 12345."
    },
    {
      "sender": "ai",
      "message": "Thanks! Your order has been shipped and will arrive tomorrow."
    }
  ]
}
```

**Response**:
```json
{
  "message": "Conversation created successfully",
  "conversation": {
    "id": 1,
    "title": "Customer Support Chat",
    "created_at": "2025-11-19T16:22:30.123456Z",
    "is_analyzed": false,
    "messages": [
      {
        "id": 1,
        "sender": "user",
        "text": "Hi, I need help with my order.",
        "timestamp": "2025-11-19T16:22:30.123456Z"
      }
    ],
    "analysis": null
  }
}
```

### 2. Analyze Conversation

**Endpoint**: `POST /api/analyse/`

**Description**: Trigger analysis on a specific conversation

**Request Body**:
```json
{
  "conversation_id": 1
}
```

**Response**:
```json
{
  "message": "Analysis completed successfully",
  "conversation_id": 1,
  "analysis": {
    "id": 1,
    "clarity_score": 8.5,
    "relevance_score": 9.0,
    "accuracy_score": 7.5,
    "completeness_score": 8.0,
    "sentiment": "positive",
    "empathy_score": 8.5,
    "avg_response_time": 15.23,
    "resolution_status": true,
    "escalation_needed": false,
    "fallback_count": 0,
    "overall_score": 8.75,
    "created_at": "2025-11-19T16:23:00.123456Z",
    "updated_at": "2025-11-19T16:23:00.123456Z"
  }
}
```

### 3. Get Reports

**Endpoint**: `GET /api/reports/`

**Description**: List all conversation analysis results with summary statistics

**Response**:
```json
{
  "total_analyses": 10,
  "average_score": 8.2,
  "escalations_needed": 2,
  "resolutions": 8,
  "analyses": [
    {
      "id": 1,
      "clarity_score": 8.5,
      "relevance_score": 9.0,
      "accuracy_score": 7.5,
      "completeness_score": 8.0,
      "sentiment": "positive",
      "empathy_score": 8.5,
      "avg_response_time": 15.23,
      "resolution_status": true,
      "escalation_needed": false,
      "fallback_count": 0,
      "overall_score": 8.75,
      "created_at": "2025-11-19T16:23:00.123456Z",
      "updated_at": "2025-11-19T16:23:00.123456Z"
    }
  ]
}
```

### 4. Get Conversation Details

**Endpoint**: `GET /api/conversations/<id>/`

**Description**: Get details of a specific conversation including its analysis

**Response**: Returns full conversation with messages and analysis (if analyzed)

## Analysis Parameters

The system evaluates conversations across the following parameters:

### Conversation Quality (0-10 scale)

- **Clarity Score**: Measures how clear and understandable the AI responses are
- **Relevance Score**: Evaluates how well the AI stayed on topic
- **Accuracy Score**: Assesses factual correctness based on confidence indicators
- **Completeness Score**: Determines if the AI provided thorough answers

### Interaction Metrics

- **Sentiment**: Detects user sentiment (positive, neutral, negative) using TextBlob
- **Empathy Score** (0-10): Measures empathetic language in AI responses
- **Average Response Time**: Calculated time between messages (in seconds)

### Resolution Metrics

- **Resolution Status**: Boolean indicating if the issue was resolved
- **Escalation Needed**: Boolean indicating if conversation should be escalated to human

### AI Operations

- **Fallback Count**: Number of times AI used fallback responses like "I don't know"

### Overall Score (0-10)

A weighted composite score combining all metrics, considering:
- Quality metrics (75% weight)
- Resolution bonus/penalty
- Sentiment impact
- Fallback penalties

## Cron Job Setup

The system includes automated daily analysis using django-crontab.

### Configuration

The cron job is configured in `settings.py`:

```python
CRONJOBS = [
    ('0 0 * * *', 'conversation_analysis.api.cron.analyze_new_conversations', '>> /tmp/cron.log')
]
```

This runs daily at midnight (00:00) to analyze all new conversations.

### Adding Cron Jobs

1. Add cron jobs to the system:
```bash
python manage.py crontab add
```

2. View active cron jobs:
```bash
python manage.py crontab show
```

3. Remove cron jobs:
```bash
python manage.py crontab remove
```

### Manual Analysis

You can manually trigger the cron job function:

```bash
python manage.py shell
```

```python
from conversation_analysis.api.cron import analyze_new_conversations
analyze_new_conversations()
```

## Database Models

### Conversation
- `title`: CharField (max 255 characters)
- `created_at`: DateTimeField (auto-generated)
- `is_analyzed`: BooleanField (tracks analysis status)

### Message
- `conversation`: ForeignKey to Conversation
- `sender`: CharField (choices: 'user' or 'ai')
- `text`: TextField
- `timestamp`: DateTimeField (auto-generated)

### ConversationAnalysis
- `conversation`: OneToOneField to Conversation
- All analysis metrics (clarity_score, relevance_score, etc.)
- `created_at`, `updated_at`: DateTimeFields

## Project Structure

```
conversation_analysis/
├── conversation_analysis/
│   ├── __init__.py
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py
│   └── api/
│       ├── __init__.py
│       ├── models.py         # Database models
│       ├── serializers.py    # DRF serializers
│       ├── views.py          # API views
│       ├── urls.py           # API URL routing
│       ├── analyzer.py       # Analysis engine
│       ├── cron.py           # Cron job functions
│       ├── apps.py
│       ├── admin.py
│       └── migrations/
├── manage.py
├── requirements.txt
└── README.md
```

## Technologies Used

- **Django 5.2.8**: Web framework
- **Django REST Framework 3.16**: API development
- **PostgreSQL**: Database (via psycopg2-binary)
- **django-crontab**: Scheduled task automation
- **TextBlob**: Sentiment analysis
- **python-dotenv**: Environment variable management

## Testing the API

### Using cURL

**Create a conversation**:
```bash
curl -X POST http://localhost:5000/api/conversations/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Chat",
    "messages": [
      {"sender": "user", "message": "Hello"},
      {"sender": "ai", "message": "Hi! How can I help you?"}
    ]
  }'
```

**Analyze a conversation**:
```bash
curl -X POST http://localhost:5000/api/analyse/ \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": 1}'
```

**Get reports**:
```bash
curl http://localhost:5000/api/reports/
```

### Using Python requests

```python
import requests

# Create conversation
response = requests.post('http://localhost:5000/api/conversations/', json={
    'title': 'Support Chat',
    'messages': [
        {'sender': 'user', 'message': 'I need help'},
        {'sender': 'ai', 'message': 'Sure! What can I help you with?'}
    ]
})
conversation_id = response.json()['conversation']['id']

# Analyze conversation
analysis_response = requests.post('http://localhost:5000/api/analyse/', json={
    'conversation_id': conversation_id
})
print(analysis_response.json())

# Get all reports
reports = requests.get('http://localhost:5000/api/reports/')
print(reports.json())
```

## Development

### Running Tests
```bash
python manage.py test
```

### Creating Superuser (for Django Admin)
```bash
python manage.py createsuperuser
```

Access admin panel at: `http://localhost:5000/admin/`

## Deployment

For production deployment, consider:

1. **Set DEBUG=False** in settings.py
2. **Configure proper SECRET_KEY**
3. **Use production WSGI server** (Gunicorn, uWSGI)
4. **Set up proper ALLOWED_HOSTS**
5. **Configure static files serving**
6. **Use environment variables** for sensitive data
7. **Set up proper logging**

Example Gunicorn command:
```bash
gunicorn conversation_analysis.wsgi:application --bind 0.0.0.0:5000
```

## License

This project is created as part of the Kipps.AI internship assignment.

## Support

For questions or issues, please refer to the project documentation or contact the development team.
