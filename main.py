
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware 
from fastapi.responses import JSONResponse
import uvicorn
import sqlite3
from datetime import datetime
from database import DatabaseManager
from pydantic import BaseModel
from ai_service import ai_service 
import traceback

# ============ APP INITIALIZATION ============
app = FastAPI(
    title="DipLora Learning API",
    description="A smart Q&A platform for digital literacy",
    version="1.0.0"
)

# ============ CORS CONFIGURATION ============
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React development server
        "http://localhost:5173",  # Vite development server
        "http://127.0.0.1:5500",  # VS Code Live Server
        "http://localhost:5500",  # Alternative Live Server
        "http://localhost:8080",  # Other local servers
        "http://localhost:8000",  # তোমার আগের পোর্ট
        "*" 
    ],
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
    expose_headers=["*"], 
    max_age=600,  
)

# Initialize database manager
db = DatabaseManager()

# Pydantic model
class QuestionCreate(BaseModel):
    topic: str
    question: str
    answer: str
    difficulty: str = "medium"

# ============ ERROR MESSAGE HELPER ============
def get_error_message(status_code: int) -> str:
    """HTTP status code অনুযায়ী user-friendly message দেবে"""
    messages = {
        400: "Bad Request - Please check your input",
        401: "Unauthorized - Please login first",
        403: "Forbidden - You don't have permission",
        404: "Not Found - The resource doesn't exist",
        405: "Method Not Allowed - Invalid HTTP method",
        500: "Internal Server Error - Please try again later",
        503: "Service Unavailable - Server is under maintenance"
    }
    return messages.get(status_code, "An error occurred")

# ============ GLOBAL ERROR HANDLERS ============
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """সব ধরনের unhandled errors কে handle করবে"""
    print(f"🔥 Unhandled Error: {exc}")
    print(f"📝 Error Details: {traceback.format_exc()}")
    
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal Server Error",
            "message": "Something went wrong on our side",
            "detail": str(exc) if str(exc) else "Unknown error",
            "path": str(request.url.path),
            "method": request.method,
            "timestamp": datetime.now().isoformat()
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """FastAPI-র HTTPException handle করবে"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "message": get_error_message(exc.status_code),
            "status_code": exc.status_code,
            "path": str(request.url.path),
            "timestamp": datetime.now().isoformat()
        }
    )

# ============ API ENDPOINTS ============

@app.get("/")
def home():
    return {
        "message": "Welcome to DipLora - Digital Literacy Platform",
        "description": "Smart Q&A platform for learning digital skills",
        "endpoints": {
            "all_questions": "/questions",
            "questions_by_topic": "/questions/{topic}",
            "api_questions": "/api/questions?topic=computer&limit=10",
            "add_question": "/api/questions/add (POST)",
            "all_topics": "/topics",
            "health_check": "/health",
            "hello": "/hello/{name}",
            "api_docs": "/docs",
            "ai_summarize": "/ai/summarize?text=YOUR_TEXT&language=bangla", 
            "ai_test": "/ai/test",  
            "ai_help": "/ai/help/{topic}"   
        }
    }

@app.get("/health")
def health_check():
    """সার্ভার হেলথ চেক"""
    try:
        # Check database connection
        conn = sqlite3.connect("data/diplora.db")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM questions")
        question_count = cursor.fetchone()[0]
        conn.close()
        
        return {
            "status": "healthy",
            "service": "DipLora Backend",
            "timestamp": datetime.now().isoformat(),
            "database": {
                "connected": True,
                "total_questions": question_count
            },
            "ai_service": {
                "status": "active",
                "mode": "mock" if ai_service.mock_mode else "real"
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Service unhealthy: {str(e)}"
        )

@app.get("/hello/{name}")
def say_hello(name: str):
    if not name or len(name.strip()) == 0:
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    
    if len(name) > 50:
        raise HTTPException(status_code=400, detail="Name too long (max 50 characters)")
    
    return {
        "message": f"Hello {name}! Welcome to DipLora",
        "name_length": len(name),
        "timestamp": datetime.now().isoformat()
    }

@app.get("/questions")
def get_all_questions():
    try:
        questions = db.get_all_questions()
        return {
            "success": True,
            "total": len(questions),
            "questions": questions,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/questions/{topic}")
def get_questions_by_topic(topic: str):
    try:
        # Input validation
        if not topic or len(topic.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="Topic cannot be empty"
            )
        
        if len(topic) > 50:
            raise HTTPException(
                status_code=400,
                detail="Topic name too long (max 50 characters)"
            )
        
        conn = sqlite3.connect("data/diplora.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM questions WHERE topic = ?", (topic,))
        questions = cursor.fetchall()
        conn.close()
        
        if not questions:
            raise HTTPException(
                status_code=404,
                detail=f"No questions found for topic: '{topic}'"
            )
            
        return {
            "success": True,
            "topic": topic,
            "count": len(questions),
            "questions": questions,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/topics")
def get_all_topics():
    try:
        conn = sqlite3.connect("data/diplora.db")
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT topic FROM questions")
        topics = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        return {
            "success": True,
            "available_topics": topics,
            "total_topics": len(topics),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/api/questions")
def get_questions(topic: str = "computer", limit: int = 10):
    try:
        # Input validation
        if limit <= 0 or limit > 100:
            raise HTTPException(
                status_code=400,
                detail="Limit must be between 1 and 100"
            )
        
        conn = sqlite3.connect("data/diplora.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
        SELECT * FROM questions 
        WHERE topic = ? 
        LIMIT ?
        ''', (topic, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        questions = []
        for row in rows:
            questions.append({
                "id": row["id"],
                "topic": row["topic"],
                "question": row["question"],
                "answer": row["answer"],
                "difficulty": row["difficulty"]
            })
        
        return {
            "success": True,
            "topic": topic,
            "count": len(questions),
            "questions": questions,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.post("/api/questions/add")
def add_question(question_data: QuestionCreate):
    try:
        # Input validation
        if not question_data.topic or len(question_data.topic.strip()) == 0:
            raise HTTPException(status_code=400, detail="Topic cannot be empty")
        
        if not question_data.question or len(question_data.question.strip()) == 0:
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        if not question_data.answer or len(question_data.answer.strip()) == 0:
            raise HTTPException(status_code=400, detail="Answer cannot be empty")
        
        success = db.add_question(
            question_data.topic,
            question_data.question,
            question_data.answer,
            question_data.difficulty
        )
        
        if success:
            return {
                "success": True,
                "message": "Question added successfully",
                "question": question_data.dict(),
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(
                status_code=400, 
                detail="Failed to add question. It may already exist."
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/api/questions/{question_id}")
def get_question_by_id(question_id: int):
    try:
        # Input validation
        if question_id <= 0:
            raise HTTPException(
                status_code=400, 
                detail="Question ID must be positive"
            )
        
        conn = sqlite3.connect("data/diplora.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
        SELECT * FROM questions WHERE id = ?
        ''', (question_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "success": True,
                "question": {
                    "id": row["id"],
                    "topic": row["topic"],
                    "question": row["question"],
                    "answer": row["answer"],
                    "difficulty": row["difficulty"]
                },
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(
                status_code=404, 
                detail=f"Question with ID {question_id} not found"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/ai/summarize")
def ai_summarize(text: str, language: str = "bangla"):
    """
    AI দিয়ে টেক্সট সামারি করো
    """
    try:
        # Input validation
        if not text or len(text.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="Text cannot be empty"
            )
        
        if len(text) > 5000:
            raise HTTPException(
                status_code=400,
                detail="Text too long (max 5000 characters)"
            )
        
        if language not in ["bangla", "english"]:
            raise HTTPException(
                status_code=400,
                detail="Language must be 'bangla' or 'english'"
            )
        
        result = ai_service.summarize_text(text, language)
        result["timestamp"] = datetime.now().isoformat()
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

@app.get("/ai/test")
def ai_test():
    """AI সার্ভিস টেস্ট এন্ডপয়েন্ট"""
    return {
        "message": "DipLora AI Service",
        "status": "active",
        "mode": "mock" if ai_service.mock_mode else "real",
        "endpoints": {
            "summarize": "/ai/summarize?text=YOUR_TEXT&language=bangla",
            "test": "/ai/test",
            "help": "/ai/help/{topic}"
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/ai/help/{topic}")
def ai_help(topic: str):
    """AI দিয়ে কোন টপিক সম্পর্কে সাহায্য নাও"""
    try:
        # Input validation
        if not topic or len(topic.strip()) == 0:
            raise HTTPException(status_code=400, detail="Topic cannot be empty")
        
        if len(topic) > 100:
            raise HTTPException(status_code=400, detail="Topic too long (max 100 characters)")
        
        test_result = ai_service.summarize_text(
            f"Explain {topic} in simple terms", 
            "english"
        )
        
        return {
            "topic": topic,
            "help": test_result,
            "message": f"AI assistance for {topic}",
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

# ============ 404 HANDLER ============
@app.exception_handler(404)
async def not_found_handler(request: Request, exc: Exception):
    """404 Not Found errors handle করবে"""
    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "error": "Resource Not Found",
            "message": f"The requested URL {request.url.path} was not found",
            "suggestions": [
                "Check the URL spelling",
                "Visit /docs for API documentation",
                "Visit / for available endpoints"
            ],
            "available_endpoints": [
                "/",
                "/questions",
                "/topics", 
                "/ai/summarize",
                "/api/questions",
                "/docs"
            ],
            "timestamp": datetime.now().isoformat()
        }
    )

# ============ SERVER START ============
if __name__ == "__main__":
    print("🚀 Starting DipLora Server...")
    print("🌐 API Docs: http://localhost:8001/docs")
    print("📚 Home: http://localhost:8001/")
    print("🤖 AI APIs: /ai/summarize, /ai/test, /ai/help/{topic}")
    print("⏹️  Press CTRL+C to stop server\n")
    uvicorn.run(app, host="0.0.0.0", port=8001)