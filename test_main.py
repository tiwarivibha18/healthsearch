import pytest
from fastapi.testclient import TestClient
from main import app, notes_db, VALID_TOKEN

client = TestClient(app)

# Test fixtures
@pytest.fixture(autouse=True)
def reset_db():
    """Clear the notes database before each test"""
    notes_db.clear()
    yield
    notes_db.clear()

@pytest.fixture
def auth_headers():
    """Return valid authentication headers"""
    return {"Authorization": f"Bearer {VALID_TOKEN}"}

# Authentication Tests
def test_add_note_without_auth():
    """Test that adding a note without authentication fails"""
    response = client.post(
        "/add_note",
        json={"patient_id": "P001", "note": "Test note"}
    )
    assert response.status_code == 403

def test_search_without_auth():
    """Test that searching without authentication fails"""
    response = client.get("/search_notes?query=test")
    assert response.status_code == 403

def test_invalid_token():
    """Test that invalid token is rejected"""
    response = client.post(
        "/add_note",
        json={"patient_id": "P001", "note": "Test note"},
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == 401

# Add Note Tests
def test_add_note_success(auth_headers):
    """Test successfully adding a valid note"""
    response = client.post(
        "/add_note",
        json={
            "patient_id": "P001",
            "note": "Patient reports chest pain and shortness of breath."
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["patient_id"] == "P001"
    assert "timestamp" in data
    assert len(notes_db) == 1

def test_add_note_invalid_patient_id(auth_headers):
    """Test that invalid patient_id is rejected"""
    response = client.post(
        "/add_note",
        json={
            "patient_id": "P@001",  # Invalid character
            "note": "Test note"
        },
        headers=auth_headers
    )
    assert response.status_code == 422

def test_add_note_empty_note(auth_headers):
    """Test that empty note is rejected"""
    response = client.post(
        "/add_note",
        json={
            "patient_id": "P001",
            "note": "   "  # Only whitespace
        },
        headers=auth_headers
    )
    assert response.status_code == 422

def test_add_note_missing_fields(auth_headers):
    """Test that missing required fields are rejected"""
    response = client.post(
        "/add_note",
        json={"patient_id": "P001"},
        headers=auth_headers
    )
    assert response.status_code == 422

def test_add_multiple_notes(auth_headers):
    """Test adding multiple notes"""
    notes = [
        {"patient_id": "P001", "note": "Patient has fever and cough."},
        {"patient_id": "P002", "note": "Patient reports headache."},
        {"patient_id": "P003", "note": "Patient has chest pain."}
    ]
    
    for note in notes:
        response = client.post("/add_note", json=note, headers=auth_headers)
        assert response.status_code == 201
    
    assert len(notes_db) == 3

# Search Tests
def test_search_notes_success(auth_headers):
    """Test successful semantic search"""
    # Add test notes
    notes = [
        {"patient_id": "P001", "note": "Patient has severe chest pain and difficulty breathing."},
        {"patient_id": "P002", "note": "Patient reports mild headache and fever."},
        {"patient_id": "P003", "note": "Patient experiencing shortness of breath."}
    ]
    
    for note in notes:
        client.post("/add_note", json=note, headers=auth_headers)
    
    # Search for similar notes
    response = client.get(
        "/search_notes?query=shortness of breath",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "shortness of breath"
    assert len(data["results"]) <= 3
    assert data["count"] == len(data["results"])
    
    # Check that results have similarity scores
    for result in data["results"]:
        assert "similarity_score" in result
        assert 0 <= result["similarity_score"] <= 1

def test_search_empty_database(auth_headers):
    """Test search with no notes in database"""
    response = client.get(
        "/search_notes?query=test query",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 0
    assert len(data["results"]) == 0

def test_search_empty_query(auth_headers):
    """Test that empty query is rejected"""
    response = client.get(
        "/search_notes?query=",
        headers=auth_headers
    )
    assert response.status_code == 400

def test_search_returns_top_3(auth_headers):
    """Test that search returns at most 3 results"""
    # Add 5 notes
    for i in range(5):
        client.post(
            "/add_note",
            json={
                "patient_id": f"P{i:03d}",
                "note": f"Patient has symptom number {i}"
            },
            headers=auth_headers
        )
    
    response = client.get(
        "/search_notes?query=symptom",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) == 3

def test_search_similarity_ordering(auth_headers):
    """Test that search results are ordered by similarity"""
    notes = [
        {"patient_id": "P001", "note": "Patient has chest pain."},
        {"patient_id": "P002", "note": "Patient has headache."},
        {"patient_id": "P003", "note": "Patient experiences chest discomfort."}
    ]
    
    for note in notes:
        client.post("/add_note", json=note, headers=auth_headers)
    
    response = client.get(
        "/search_notes?query=chest pain",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Check that similarities are in descending order
    scores = [r["similarity_score"] for r in data["results"]]
    assert scores == sorted(scores, reverse=True)

# Health Check Tests
def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "notes_count" in data
    assert "timestamp" in data

def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"