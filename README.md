# HealthSearch API

A FastAPI-based semantic search service for medical notes using text embeddings and vector similarity.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip package manager
- Docker (optional, for containerized deployment)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd healthsearch
```

2. **Create a virtual environment** (recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Docker Deployment (Bonus Feature ✅)

1. **Build and run with Docker Compose**
```bash
docker-compose up --build
```

2. **Or build and run with Docker directly**
```bash
docker build -t healthsearch .
docker run -p 8000:8000 healthsearch
```

## 📚 API Documentation

### Authentication
All endpoints (except `/health` and `/`) require Bearer token authentication.

**Token:** `checkmed_secret_token_12345`

**Usage:**
```bash
Authorization: Bearer checkmed_secret_token_12345
```

### Endpoints

#### 1. Add Note
**POST** `/add_note`

Add a clinical note with automatic embedding generation.

**Request:**
```bash
curl -X POST "http://localhost:8000/add_note" \
  -H "Authorization: Bearer checkmed_secret_token_12345" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "P001",
    "note": "Patient reports chest pain and shortness of breath."
  }'
```

**Response:**
```json
{
  "message": "Note added successfully",
  "patient_id": "P001",
  "note_id": 0,
  "timestamp": "2025-10-18T12:34:56.789123"
}
```

#### 2. Search Notes
**GET** `/search_notes`

Perform semantic search to find similar clinical notes.

**Request:**
```bash
curl -X GET "http://localhost:8000/search_notes?query=shortness%20of%20breath" \
  -H "Authorization: Bearer checkmed_secret_token_12345"
```

**Response:**
```json
{
  "query": "shortness of breath",
  "results": [
    {
      "patient_id": "P001",
      "note": "Patient reports chest pain and shortness of breath.",
      "similarity_score": 0.8752,
      "timestamp": "2025-10-18T12:34:56.789123"
    }
  ],
  "count": 1
}
```

#### 3. Health Check
**GET** `/health`

Check API health status (no authentication required).

**Request:**
```bash
curl -X GET "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "notes_count": 5,
  "timestamp": "2025-10-18T12:34:56.789123"
}
```

### Interactive Documentation
FastAPI provides automatic interactive API documentation:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 🧪 Testing (Bonus Feature ✅)

Run the comprehensive test suite:

```bash
pytest test_main.py -v
```

**Test Coverage:**
- Authentication and security
- Note ingestion and validation
- Semantic search functionality
- Edge cases and error handling
- Input sanitization

## 🏗️ Architecture & Design Decisions

### Technology Choices

**FastAPI Framework**
- Modern async support for high performance
- Automatic OpenAPI documentation
- Built-in data validation with Pydantic
- Excellent developer experience

**Sentence Transformers (all-MiniLM-L6-v2)**
- Lightweight yet effective embedding model (~80MB)
- Good balance between speed and accuracy
- Produces 384-dimensional embeddings
- Pre-trained on diverse text data

**In-Memory Vector Storage**
- Simple and fast for demonstration purposes
- No external dependencies required
- Easy to test and iterate
- Production upgrade path available (see below)

### Security Implementation

1. **Bearer Token Authentication**
   - Static token approach for simplicity
   - Applied to all data endpoints
   - Proper HTTP 401/403 responses

2. **Input Validation**
   - Pydantic models for type safety
   - Custom validators for patient_id format
   - Text length limits to prevent abuse
   - Whitespace sanitization

3. **Error Handling**
   - Structured logging for debugging
   - Appropriate HTTP status codes
   - No sensitive information in error messages

### Vector Search Implementation

**Cosine Similarity Calculation**
```
similarity = dot(v1, v2) / (||v1|| * ||v2||)
```

The implementation:
- Generates embeddings on-the-fly for queries
- Computes similarity with all stored embeddings
- Returns top 3 most similar results
- Handles edge cases (empty database, zero vectors)

### Code Organization

```
healthsearch/
├── main.py              # FastAPI application
├── test_main.py         # Unit tests
├── requirements.txt     # Dependencies
├── Dockerfile          # Container definition
├── docker-compose.yml  # Container orchestration
└── README.md           # Documentation
```

**Separation of Concerns:**
- Authentication logic isolated in dependency
- Embedding generation in dedicated function
- Clear Pydantic models for API contracts
- Comprehensive logging throughout

## 🎯 Design Trade-offs

### 1. In-Memory vs. Database Storage

**Chosen:** In-memory list storage

**Rationale:**
- Faster development and testing
- Zero external dependencies
- Sufficient for demonstration
- Easy to understand and debug

**Production Alternative:** PostgreSQL with pgvector extension for persistent, scalable vector storage

### 2. Synchronous vs. Async Endpoints

**Chosen:** Sync endpoint implementations with async FastAPI

**Rationale:**
- Sentence transformer operations are CPU-bound
- No blocking I/O in current implementation
- Simpler code for time-boxed task
- FastAPI handles async/sync mixing well

**Future Enhancement:** Async embedding generation with background workers for high-load scenarios

### 3. Real vs. Mock Embeddings

**Chosen:** Real sentence-transformers model with fallback

**Rationale:**
- Demonstrates genuine ML integration
- Produces meaningful semantic similarity
- Lightweight model suitable for local dev
- Fallback ensures robustness

### 4. Static vs. Dynamic Authentication

**Chosen:** Static bearer token

**Rationale:**
- Meets security requirement simply
- No database needed for user management
- Easy to test and demonstrate
- Clear upgrade path to OAuth2/JWT

## 📊 Time Spent

**Total Time:** ~3.5 hours

**Breakdown:**
- Initial setup and FastAPI skeleton: 30 minutes
- Core endpoints implementation: 1 hour
- Security and validation: 45 minutes
- Testing suite: 1 hour
- Docker containerization: 15 minutes
- Documentation: 30 minutes

## ✨ Implemented Features

### Core Requirements ✅
- [x] FastAPI backend with RESTful APIs
- [x] POST /add_note endpoint
- [x] GET /search_notes endpoint
- [x] Text embedding generation
- [x] Cosine similarity search
- [x] Bearer token authentication
- [x] Input validation and sanitization
- [x] Error handling and logging
- [x] Appropriate HTTP status codes

### Bonus Features ✅
- [x] Docker containerization (Dockerfile + docker-compose.yml)
- [x] Comprehensive unit tests (pytest)
- [x] Health check endpoint
- [x] Interactive API documentation

### Not Implemented
- [ ] PostgreSQL with pgvector (chose in-memory for simplicity)
- [ ] Rate limiting (out of scope for time-boxed task)
- [ ] Async background processing (not needed for current scale)

## 🔮 Future Improvements

Given more time, here are potential enhancements:

1. **Production Database**
   - Integrate PostgreSQL with pgvector extension
   - Implement connection pooling
   - Add migration scripts

2. **Enhanced Security**
   - JWT token generation and validation
   - Role-based access control (RBAC)
   - Rate limiting per client
   - API key rotation mechanism

3. **Performance Optimizations**
   - Cache embeddings for frequently searched queries
   - Batch processing for multiple note additions
   - Approximate nearest neighbor search (FAISS/Annoy)
   - Load embeddings only once at startup

4. **Observability**
   - Prometheus metrics endpoint
   - Distributed tracing (OpenTelemetry)
   - Structured logging with correlation IDs
   - Performance monitoring dashboard

5. **Testing**
   - Integration tests with test database
   - Load testing with locust
   - Security testing (OWASP)
   - Test coverage reporting

6. **API Enhancements**
   - Pagination for search results
   - Filtering by patient_id, date range
   - Bulk note upload endpoint
   - Delete/update note endpoints
   - Advanced query syntax

## 🛡️ Known Limitations

1. **Data Persistence:** All data is lost on application restart (in-memory storage)
2. **Scalability:** Linear search O(n) not suitable for large datasets (>10k notes)
3. **Concurrency:** No thread-safety mechanisms for concurrent writes
4. **Authentication:** Static token should be environment variable in production
5. **Model Loading:** Embedding model loads at startup (~5 seconds)

## 🔧 Configuration

Key configuration values (currently hardcoded, should be environment variables in production):

```python
VALID_TOKEN = "checkmed_secret_token_12345"  # Authentication token
MODEL_NAME = "all-MiniLM-L6-v2"              # Sentence transformer model
TOP_K_RESULTS = 3                             # Number of search results
MAX_NOTE_LENGTH = 5000                        # Maximum note character count
```

## 📝 Assumptions Made

1. **Single-user scenario:** No concurrent write conflicts expected
2. **English language:** Embedding model optimized for English text
3. **Moderate data volume:** In-memory storage adequate (<1000 notes)
4. **Clinical notes format:** Free-text without structured fields
5. **Similarity threshold:** No minimum threshold; always return top 3
6. **Static token security:** Acceptable for internal/demo use case

## 🎓 Learning Outcomes

This project demonstrates:
- FastAPI best practices and async patterns
- Integration of ML models in production APIs
- Vector similarity search implementation
- RESTful API design with proper authentication
- Test-driven development approach
- Docker containerization skills
- Clear technical documentation
