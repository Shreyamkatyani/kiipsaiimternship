# Post-Conversation Analysis System

## Overview

This is a Django REST Framework application designed to perform automated post-conversation analysis on chat messages between AI agents and human users. The system evaluates conversations across 10+ comprehensive metrics including conversation quality (clarity, relevance, accuracy, completeness), interaction metrics (sentiment, empathy, response time), resolution status, escalation needs, and AI operational metrics. It provides a REST API for creating conversations, triggering manual analysis, and retrieving detailed analytical reports, while also supporting automated daily batch processing via cron jobs.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Framework
**Decision**: Django REST Framework (DRF)  
**Rationale**: Provides robust API capabilities with built-in serialization, authentication, and viewsets. Django's ORM simplifies database interactions and migrations. DRF offers comprehensive tools for building RESTful APIs quickly.  
**Alternatives Considered**: Flask with Flask-RESTful (lighter but requires more manual configuration)  
**Pros**: Mature ecosystem, excellent documentation, built-in admin panel, strong ORM  
**Cons**: Heavier framework with more overhead than microframeworks

### Database Layer
**Decision**: PostgreSQL with Django ORM  
**Rationale**: PostgreSQL provides ACID compliance, robust relational data handling, and excellent performance for complex queries. The application uses environment variables (PGDATABASE, PGUSER, PGPASSWORD, PGHOST, PGPORT) for database configuration, enabling flexible deployment across environments.  
**Data Models**:
- `Conversation`: Stores conversation metadata (title, created_at, is_analyzed flag)
- `Message`: Stores individual messages with sender type (user/ai), text content, and timestamps
- `ConversationAnalysis`: Stores 10+ analytical metrics as floating-point scores and categorical values

**Relationships**: One-to-many between Conversation and Message; one-to-one between Conversation and ConversationAnalysis

### Analysis Engine
**Decision**: Custom `ConversationAnalyzer` class with NLP libraries (TextBlob, NLTK)  
**Rationale**: Provides domain-specific analysis tailored to conversation quality metrics. TextBlob offers simple sentiment analysis and text processing. The analyzer computes scores for clarity, relevance, accuracy, completeness, empathy, sentiment, resolution status, and fallback frequency.  
**Processing Flow**:
1. Extract user and AI messages separately
2. Calculate individual metrics using NLP and heuristic algorithms
3. Aggregate into overall satisfaction score
4. Store results in ConversationAnalysis model

**Pros**: Flexible, customizable to specific business needs  
**Cons**: Requires ongoing tuning and validation of scoring algorithms

### API Architecture
**Decision**: RESTful API with three primary endpoints  
**Endpoints**:
- `POST /api/conversations/`: Create new conversation with messages
- `POST /api/analyse/`: Trigger manual analysis on specific conversation
- `GET /api/reports/`: Retrieve analysis reports (likely supports filtering)
- `GET /api/conversations/<id>/`: Retrieve conversation details with analysis

**Serialization**: DRF serializers handle JSON conversion with nested relationships (ConversationSerializer includes MessageSerializer and ConversationAnalysisSerializer)  
**Rationale**: Clean separation of concerns, RESTful conventions make API intuitive and predictable

### Automated Processing
**Decision**: Django-crontab for scheduled batch analysis  
**Rationale**: The `analyze_new_conversations()` function runs daily at midnight to process all unanalyzed conversations. This prevents real-time analysis overhead during conversation creation while ensuring timely processing.  
**Implementation**: Queries conversations where `is_analyzed=False`, runs analysis, creates/updates ConversationAnalysis records, marks conversations as analyzed  
**Error Handling**: Continues processing on individual failures, logs errors for monitoring  
**Pros**: Reduces API response times, enables batch optimization  
**Cons**: Analysis not immediately available after conversation creation

### Configuration Management
**Decision**: python-dotenv for environment variables  
**Rationale**: Separates configuration from code, enables different settings per environment (development, staging, production). Loads database credentials, secret keys, and other sensitive data from `.env` file.  
**Security**: Keeps SECRET_KEY and database credentials out of version control

### Application Structure
**Decision**: Django app pattern with `conversation_analysis.api` as primary app  
**Rationale**: Follows Django best practices with clear separation:
- `models.py`: Data layer
- `serializers.py`: API serialization layer
- `views.py`: Request handling and business logic
- `analyzer.py`: Core analysis algorithms
- `cron.py`: Scheduled task definitions
- `urls.py`: API routing

**Pros**: Clear separation of concerns, scalable structure  
**Cons**: More files to navigate for smaller projects

## External Dependencies

### Core Framework
- **Django 5.2.8**: Web framework providing ORM, admin interface, and project structure
- **djangorestframework 3.16.1**: REST API framework with serializers and viewsets

### Database
- **psycopg2-binary 2.9.11**: PostgreSQL database adapter for Python/Django
- **Database Configuration**: Expects PostgreSQL with connection via environment variables (PGDATABASE, PGUSER, PGPASSWORD, PGHOST, PGPORT)

### Natural Language Processing
- **textblob 0.19.0**: Sentiment analysis and text processing
- **nltk 3.9.2**: Natural language toolkit for advanced text analysis
- **Purpose**: Power the conversation analysis metrics (sentiment detection, clarity scoring, empathy evaluation)

### Task Scheduling
- **django-crontab 0.7.1**: Cron job integration for Django
- **Purpose**: Enables daily automated analysis at midnight via `analyze_new_conversations()` function

### AI Integration (Optional)
- **openai 2.8.1**: OpenAI API client
- **Purpose**: Not currently used in visible code but likely intended for enhanced AI-powered analysis or conversation generation

### Utilities
- **python-dotenv 1.2.1**: Environment variable management from `.env` files
- **httpx 0.28.1**: HTTP client (potentially for external API calls)

### Development/Testing
- **joblib 1.5.2**: Parallel processing and caching utilities
- **tqdm 4.67.1**: Progress bar utility

### Deployment Considerations
- Application expects PostgreSQL database to be provisioned separately
- Requires environment variables to be set for database connection
- Cron job must be configured in deployment environment (django-crontab requires system cron access)
- Static files handling not visible in current configuration
- Debug mode currently enabled (DEBUG=True) - should be disabled in production