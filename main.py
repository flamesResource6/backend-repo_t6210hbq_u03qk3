import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

from database import db, create_document, get_documents
from schemas import User, BlogPost, ContactMessage

app = FastAPI(title="SaaS Landing API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "SaaS API running"}

@app.get("/test")
def test_database():
    response = {
        "backend": "✅ Running",
        "database": "❌ Not Available",
        "database_url": None,
        "database_name": None,
        "connection_status": "Not Connected",
        "collections": []
    }
    try:
        if db is not None:
            response["database"] = "✅ Connected & Working"
            response["database_url"] = "✅ Set" if os.getenv("DATABASE_URL") else "❌ Not Set"
            response["database_name"] = db.name if hasattr(db, 'name') else "✅ Connected"
            response["connection_status"] = "Connected"
            try:
                collections = db.list_collection_names()
                response["collections"] = collections[:10]
            except Exception as e:
                response["database"] = f"⚠️  Connected but Error: {str(e)[:50]}"
    except Exception as e:
        response["database"] = f"❌ Error: {str(e)[:50]}"
    return response

# ---------- Auth (very simple demo endpoints) ----------
class SignupRequest(BaseModel):
    name: str
    email: EmailStr
    password_hash: str
    plan: str = "free"

class LoginRequest(BaseModel):
    email: EmailStr
    password_hash: str

@app.post("/api/auth/signup")
def signup(payload: SignupRequest):
    # Check if user exists
    existing = db["user"].find_one({"email": str(payload.email)}) if db else None
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(
        name=payload.name,
        email=payload.email,
        password_hash=payload.password_hash,
        plan=payload.plan,
    )
    user_id = create_document("user", user)
    return {"ok": True, "user_id": user_id}

@app.post("/api/auth/login")
def login(payload: LoginRequest):
    # NOTE: In real apps, compare bcrypt hashes securely
    doc = db["user"].find_one({"email": str(payload.email)}) if db else None
    if not doc:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if doc.get("password_hash") != payload.password_hash:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"ok": True, "user": {"name": doc.get("name"), "email": doc.get("email"), "plan": doc.get("plan")}}

# ---------- Blog ----------
@app.get("/api/blog", response_model=List[BlogPost])
def list_blog():
    docs = get_documents("blogpost", {}, limit=20)
    # Convert Mongo docs to Pydantic
    items: List[BlogPost] = []
    for d in docs:
        items.append(BlogPost(
            title=d.get("title", ""),
            slug=d.get("slug", ""),
            excerpt=d.get("excerpt", ""),
            content=d.get("content", ""),
            tags=d.get("tags", []),
            author=d.get("author", "Team"),
            published_at=d.get("published_at"),
            featured=d.get("featured", False)
        ))
    return items

class BlogCreate(BaseModel):
    title: str
    slug: str
    excerpt: str
    content: str
    tags: List[str] = []
    author: str = "Team"
    featured: bool = False

@app.post("/api/blog")
def create_blog(payload: BlogCreate):
    post = BlogPost(**payload.model_dump(), published_at=datetime.utcnow())
    post_id = create_document("blogpost", post)
    return {"ok": True, "id": post_id}

# ---------- Contact ----------
class ContactRequest(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str

@app.post("/api/contact")
def contact(payload: ContactRequest):
    msg = ContactMessage(**payload.model_dump())
    _id = create_document("contactmessage", msg)
    return {"ok": True, "id": _id}

