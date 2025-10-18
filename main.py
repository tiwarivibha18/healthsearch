from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, validator
from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
import logging
from datetime import datetime
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="HealthSearch API",
    description="Semantic search over medical notes using text embeddings",
    version="1.0.0"
)

# Security
security = HTTPBearer()
VALID_TOKEN = "checkmed_secret_token_12345"

# Initialize embedding model
try:
    model = SentenceTransformer('all-MiniLM-L6-v2')
    logger.info("Embedding model loaded successfully")
except Exception as e:
    logger.error(f"Failed to load embedding model: {e}")
    model = None

# In-memory storage
notes_db = []

# Pydantic Models
class NoteRequest(BaseModel):
    patient_id: str = Field(..., min_length=1, max_length=50)
    note: str = Field(..., min_length=1, max_length=5000)
    
    @validator('patient_id')
    def validate_patient_id(cls, v):
        if not re.match(r'^[A-Za-z0-9_-]+$', v):
            raise ValueError('patient_id must contain only alphanumeric characters, hyphens, and underscores')
        return v
    
    @validator('note')
    def validate_note(cls, v):
        # Basic sanitization
        sanitized = v.strip()
        if not sanitized:
            raise ValueError('note cannot be empty or only whitespace')
        return sanitized

class NoteResponse(BaseModel):
    patient_id: str
    note: str
    similarity_score: Optional[float] = None
    timestamp: str

class SearchResponse(BaseModel):
    query: str
    results: List[NoteResponse]
    count: int

class HealthResponse(BaseModel):
    status: str
    message: str

# Authentication dependency
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials.credentials != VALID_TOKEN:
        logger.warning(f"Invalid authentication attempt")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials

# Helper functions
def generate_embedding(text: str) -> np.ndarray:
    """Generate embedding vector for given text"""
    if model is None:
        # Fallback to random vector for demonstration
        logger.warning("Using random embeddings as model is not available")
        return np.random.rand(384).astype(np.float32)
    
    try:
        embedding = model.encode(text)
        return embedding
    except Exception as e:
        logger.error(f"Error generating embedding: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate text embedding"
        )

def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """Calculate cosine similarity between two vectors"""
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return float(dot_product / (norm1 * norm2))

# API Endpoints
@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check"""
    return HealthResponse(
        status="healthy",
        message="HealthSearch API is running"
    )

@app.post("/add_note", status_code=status.HTTP_201_CREATED)
async def add_note(
    note_request: NoteRequest,
    token: str = Depends(verify_token)
):
    """
    Add a clinical note with semantic embedding generation
    
    - **patient_id**: Unique patient identifier
    - **note**: Clinical note text content
    """
    try:
        # Generate embedding
        embedding = generate_embedding(note_request.note)
        
        # Create note entry
        note_entry = {
            "patient_id": note_request.patient_id,
            "note": note_request.note,
            "embedding": embedding,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Store in database
        notes_db.append(note_entry)
        
        logger.info(f"Added note for patient {note_request.patient_id}")
        
        return {
            "message": "Note added successfully",
            "patient_id": note_request.patient_id,
            "note_id": len(notes_db) - 1,
            "timestamp": note_entry["timestamp"]
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error adding note: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process note"
        )

@app.get("/search_notes", response_model=SearchResponse)
async def search_notes(
    query: str,
    token: str = Depends(verify_token)
):
    """
    Search clinical notes using semantic similarity
    
    - **query**: Search query text
    """
    try:
        # Input validation
        if not query or not query.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query parameter cannot be empty"
            )
        
        query = query.strip()
        
        # Check if database is empty
        if not notes_db:
            return SearchResponse(
                query=query,
                results=[],
                count=0
            )
        
        # Generate query embedding
        query_embedding = generate_embedding(query)
        
        # Calculate similarities
        similarities = []
        for idx, note_entry in enumerate(notes_db):
            similarity = cosine_similarity(query_embedding, note_entry["embedding"])
            similarities.append({
                "index": idx,
                "similarity": similarity,
                "patient_id": note_entry["patient_id"],
                "note": note_entry["note"],
                "timestamp": note_entry["timestamp"]
            })
        
        # Sort by similarity (descending) and get top 3
        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        top_results = similarities[:3]
        
        # Format response
        results = [
            NoteResponse(
                patient_id=result["patient_id"],
                note=result["note"],
                similarity_score=round(result["similarity"], 4),
                timestamp=result["timestamp"]
            )
            for result in top_results
        ]
        
        logger.info(f"Search completed for query: '{query}' - {len(results)} results")
        
        return SearchResponse(
            query=query,
            results=results,
            count=len(results)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during search: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to perform search"
        )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "notes_count": len(notes_db),
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)