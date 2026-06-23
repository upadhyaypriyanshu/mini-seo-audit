# Mini SEO Audit Platform

A backend system that allows users to create projects, add URLs, perform SEO audits asynchronously, and view aggregated dashboard statistics.

## Tech Stack

- **FastAPI** - Modern, fast web framework
- **PostgreSQL** - Production database
- **SQLAlchemy** - ORM for database operations
- **Redis** - Message broker for Celery
- **Celery** - Distributed task queue for async processing
- **Docker Compose** - Container orchestration
- **BeautifulSoup4** - HTML parsing for SEO analysis

## Features

✅ Project Management - Create and manage SEO audit projects  
✅ URL Management - Add multiple URLs per project  
✅ Async Audit Processing - Background processing with Celery  
✅ Audit Status Tracking - PENDING → PROCESSING → COMPLETED/FAILED  
✅ SEO Data Extraction - Title, meta description, H1 count, word count, status code  
✅ Dashboard API - Aggregated project statistics  
✅ Retry Mechanism - Requeue failed audits  
✅ Search & Filters - URL search, status filtering, pagination  
✅ Error Handling - Comprehensive error messages and logging  

## Installation

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- Git

### Local Setup (without Docker)

1. **Clone the repository**
   ```bash
   cd mini-seo-audit
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   copy .env.example .env  # On Linux/macOS: cp .env.example .env
   ```
   
   Edit `.env`:
   ```env
   DATABASE_URL=sqlite:///./test.db
   CELERY_BROKER_URL=redis://localhost:6379/0
   CELERY_RESULT_BACKEND=redis://localhost:6379/0
   DEBUG=False
   ```

5. **Start Redis**
   - If Redis is installed locally:
     ```bash
     redis-server
     ```
   - On Windows, use Redis Desktop or a Redis service if installed.

6. **Initialize database**
   ```bash
   python -c "from app.database import init_db; init_db()"
   ```

7. **Run FastAPI server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

8. **Start Celery worker** (in another terminal)
   ```bash
   celery -A app.tasks.audit_task worker --pool=solo --loglevel=info
   ```

   - Use `--pool=solo` on Windows to avoid multiprocessing permission errors.

### Docker Setup (Recommended)

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **Access services**
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Postgres: localhost:5432
   - Redis: localhost:6379

3. **Stop services**
   ```bash
   docker-compose down
   ```

## API Documentation

### Base URL
```
http://localhost:8000
```

### Project Endpoints

#### Create Project
```http
POST /projects
Content-Type: application/json

{
  "name": "My Website"
}
```

Response (201):
```json
{
  "id": 1,
  "name": "My Website",
  "created_at": "2024-01-15T10:30:00"
}
```

#### List Projects
```http
GET /projects?skip=0&limit=10
```

Response (200):
```json
[
  {
    "id": 1,
    "name": "My Website",
    "created_at": "2024-01-15T10:30:00"
  }
]
```

#### Get Project
```http
GET /projects/{project_id}
```

### URL Management Endpoints

#### Add URL to Project
```http
POST /projects/{project_id}/urls
Content-Type: application/json

{
  "url": "https://example.com"
}
```

Response (201):
```json
{
  "id": 1,
  "project_id": 1,
  "url": "https://example.com",
  "created_at": "2024-01-15T10:35:00"
}
```

#### List Project URLs
```http
GET /projects/{project_id}/urls?skip=0&limit=10
```

### Audit Endpoints

#### Start Project Audit
Triggers audits for all URLs in a project asynchronously.

```http
POST /projects/{project_id}/start-audit
```

Response (202 Accepted):
```json
{
  "message": "Audit started",
  "project_id": 1,
  "urls_queued": 5
}
```

#### List Audits (with filtering & searching)
```http
GET /audits?project_id=1&status_filter=COMPLETED&search_url=example&skip=0&limit=10&order_by=created_at&order_dir=desc
```

Query Parameters:
- `project_id` - Filter by project
- `status_filter` - Filter by status (PENDING, PROCESSING, COMPLETED, FAILED)
- `search_url` - Search URLs containing this substring
- `skip` - Pagination offset
- `limit` - Pagination limit (1-100)
- `order_by` - Sort by (created_at, status, url_id)
- `order_dir` - Sort direction (asc, desc)

Response (200):
```json
[
  {
    "id": 1,
    "url_id": 1,
    "status": "COMPLETED",
    "title": "Example Domain",
    "meta_description": "Example Domain. This domain is for use in examples and documentation.",
    "h1_count": 1,
    "word_count": 285,
    "status_code": 200,
    "error_message": null,
    "created_at": "2024-01-15T10:40:00",
    "updated_at": "2024-01-15T10:41:15"
  }
]
```

#### Get Audit Details
```http
GET /audits/{audit_id}
```

#### Retry Failed Audit
```http
POST /audits/{audit_id}/retry
```

Response (202 Accepted):
```json
{
  "message": "Audit retry queued",
  "audit_id": 1
}
```

#### Dashboard Statistics
```http
GET /audits/dashboard/{project_id}
```

Response (200):
```json
{
  "total_urls": 10,
  "completed": 8,
  "failed": 1,
  "pending": 0,
  "processing": 1,
  "average_word_count": 1250.5
}
```

## Database Models

### Project
| Field | Type | Description |
|-------|------|-------------|
| id | Integer | Primary key |
| name | String | Unique project name |
| created_at | DateTime | Creation timestamp |

### URL
| Field | Type | Description |
|-------|------|-------------|
| id | Integer | Primary key |
| project_id | Integer | Foreign key to Project |
| url | String | URL to audit |
| created_at | DateTime | Creation timestamp |

### Audit
| Field | Type | Description |
|-------|------|-------------|
| id | Integer | Primary key |
| url_id | Integer | Foreign key to URL (unique) |
| status | String | PENDING, PROCESSING, COMPLETED, FAILED |
| title | String | Page title tag |
| meta_description | String | Meta description tag |
| h1_count | Integer | Number of H1 tags |
| word_count | Integer | Total words on page |
| status_code | Integer | HTTP status code |
| error_message | String | Error details if failed |
| created_at | DateTime | Creation timestamp |
| updated_at | DateTime | Last update timestamp |

## Architecture Overview

### Components

```
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Application                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │  Project     │  │  URL         │  │  Audit       │       │
│  │  Routers     │  │  Routers     │  │  Routers     │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└─────────────────────────────────────────────────────────────┘
           │                    │                    │
           └────────────────────┼────────────────────┘
                                │
                    ┌───────────▼──────────┐
                    │  SQLAlchemy ORM      │
                    │  (Database Layer)    │
                    └───────────┬──────────┘
                                │
                    ┌───────────▼──────────┐
                    │  PostgreSQL DB       │
                    │  (Production DB)     │
                    └──────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    Celery Task Queue                         │
├─────────────────────────────────────────────────────────────┤
│  Broker: Redis                                              │
│  Task: process_url_audit                                    │
│  - Fetches URL                                              │
│  - Extracts SEO data                                        │
│  - Updates Audit record                                     │
└─────────────────────────────────────────────────────────────┘
```

### Audit Flow

```
1. User creates project
2. User adds URLs to project
3. User calls POST /projects/{id}/start-audit
4. API updates audit status to PROCESSING
5. API queues Celery tasks (one per URL)
6. Celery worker processes task:
   - Fetches URL content
   - Parses HTML with BeautifulSoup
   - Extracts: title, meta_description, h1_count, word_count, status_code
   - Saves to database
   - Updates audit status to COMPLETED/FAILED
7. User views results via GET /audits or /audits/dashboard/{project_id}
```

## Error Handling

The API provides comprehensive error responses:

```json
{
  "detail": "Project with name 'My Site' already exists"
}
```

Common status codes:
- `200` - Success
- `201` - Resource created
- `202` - Request accepted (async processing)
- `400` - Bad request
- `404` - Resource not found
- `500` - Server error

## Testing

### Using curl

1. **Create a project**
   ```bash
   curl -X POST http://localhost:8000/projects \
     -H "Content-Type: application/json" \
     -d '{"name": "Test Site"}'
   ```

2. **Add URLs**
   ```bash
   curl -X POST http://localhost:8000/projects/1/urls \
     -H "Content-Type: application/json" \
     -d '{"url": "https://example.com"}'
   ```

3. **Start audit**
   ```bash
   curl -X POST http://localhost:8000/projects/1/start-audit
   ```

4. **Check results**
   ```bash
   curl http://localhost:8000/audits/dashboard/1
   ```

### Using API Documentation

Visit http://localhost:8000/docs for interactive Swagger UI

## Configuration

Edit `.env` to customize:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/seo_audit
# For local dev: sqlite:///./test.db

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# API
API_TITLE=Mini SEO Audit API
API_VERSION=1.0.0
DEBUG=False
```

## Assumptions

1. **Single Audit per URL** - Each URL has one audit record that gets updated on retries
2. **Timeout of 10 seconds** - HTTP requests timeout after 10 seconds
3. **Max 2 retries** - Failed tasks retry up to 2 times before giving up
4. **SQLite default** - Development uses SQLite, production should use PostgreSQL
5. **Basic HTML parsing** - Uses BeautifulSoup for HTML extraction, no JavaScript rendering
6. **Word count** - Removes script/style tags before counting words

## Future Enhancements

- [ ] Screenshot capture for visual SEO analysis
- [ ] JavaScript rendering support (Selenium/Playwright)
- [ ] Advanced SEO metrics (Lighthouse scores)
- [ ] Email notifications on audit completion
- [ ] Scheduled recurring audits
- [ ] Role-based access control
- [ ] API rate limiting
- [ ] Webhook support for audit events
- [ ] Advanced analytics and reporting

## Troubleshooting

### Redis Connection Error
```
Ensure Redis is running: redis-cli ping
Should return: PONG
```

### Database Connection Error
```
Check DATABASE_URL in .env
Verify database credentials and port
```

### Celery Tasks Not Processing
```
1. Check Celery worker is running
2. Verify Redis connection
3. Check worker logs for errors
```

### Port Already in Use
```bash
# Change port in docker-compose.yml or run locally on different port:
uvicorn app.main:app --port 8001
```

## Contributing

1. Fork the repository
2. Create a feature branch
   ```bash
   git checkout -b feature/improvement
   ```
3. Make changes
4. Commit your changes
   ```bash
   git add .
   git commit -m "Add improvement"
   ```
5. Push the branch to GitHub
   ```bash
   git push origin feature/improvement
   ```
6. Open a Pull Request on GitHub

## Publish to GitHub

If you are ready to push the main project to GitHub:

1. Initialize Git (if not already initialized)
   ```bash
   git init
   git remote add origin https://github.com/<your-user>/<your-repo>.git
   ```
2. Add files and commit
   ```bash
   git add .
   git commit -m "Initial commit"
   ```
3. Push to GitHub
   ```bash
   git branch -M main
   git push -u origin main
   ```

## License

MIT License - see LICENSE file for details

## Support

For issues and questions, please open a GitHub issue or contact the development team.
