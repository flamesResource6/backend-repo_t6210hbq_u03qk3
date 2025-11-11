"""
Database Schemas for the SaaS demo

Each Pydantic model represents a collection in MongoDB. The collection name
is the lowercase of the class name (e.g., User -> "user").
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime

class User(BaseModel):
    """
    Users collection schema
    Collection name: "user"
    """
    name: str = Field(..., description="Full name")
    email: EmailStr = Field(..., description="Email address")
    password_hash: str = Field(..., description="BCrypt password hash")
    plan: str = Field("free", description="Pricing plan: free, pro, business")
    is_active: bool = Field(True, description="Whether user is active")

class BlogPost(BaseModel):
    """
    Blog posts collection schema
    Collection name: "blogpost"
    """
    title: str
    slug: str
    excerpt: str
    content: str
    tags: List[str] = []
    author: str = "Team"
    published_at: Optional[datetime] = None
    featured: bool = False

class ContactMessage(BaseModel):
    """
    Contact form submissions
    Collection name: "contactmessage"
    """
    name: str
    email: EmailStr
    subject: str
    message: str

