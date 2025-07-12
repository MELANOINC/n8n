from fastapi import FastAPI, APIRouter, HTTPException, Query
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import re


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models for Ideas
class IdeaCreate(BaseModel):
    title: str
    content: str = ""
    category: str = "General"
    tags: List[str] = []

class IdeaUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    archived: Optional[bool] = None

class Idea(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    content: str = ""
    category: str = "General"
    tags: List[str] = []
    archived: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Legacy Models (keeping for compatibility)
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

# Legacy routes
@api_router.get("/")
async def root():
    return {"message": "Idea Logger API"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

# Ideas CRUD routes
@api_router.post("/ideas", response_model=Idea)
async def create_idea(idea_data: IdeaCreate):
    """Create a new idea"""
    idea_dict = idea_data.dict()
    idea_obj = Idea(**idea_dict)
    
    # Insert into database
    await db.ideas.insert_one(idea_obj.dict())
    return idea_obj

@api_router.get("/ideas", response_model=List[Idea])
async def get_ideas(
    category: Optional[str] = Query(None, description="Filter by category"),
    tag: Optional[str] = Query(None, description="Filter by tag"),
    archived: Optional[bool] = Query(False, description="Include archived ideas"),
    limit: int = Query(100, description="Maximum number of ideas to return")
):
    """Get all ideas with optional filtering"""
    # Build filter query
    filter_query = {}
    
    if not archived:
        filter_query["archived"] = {"$ne": True}
    
    if category:
        filter_query["category"] = category
        
    if tag:
        filter_query["tags"] = {"$in": [tag]}
    
    # Get ideas from database
    ideas = await db.ideas.find(filter_query).sort("updated_at", -1).limit(limit).to_list(limit)
    return [Idea(**idea) for idea in ideas]

@api_router.get("/ideas/search")
async def search_ideas(
    q: str = Query(..., description="Search query"),
    archived: bool = Query(False, description="Include archived ideas"),
    limit: int = Query(50, description="Maximum number of results")
):
    """Search ideas by title and content"""
    # Build search filter
    filter_query = {
        "$or": [
            {"title": {"$regex": q, "$options": "i"}},
            {"content": {"$regex": q, "$options": "i"}},
            {"tags": {"$regex": q, "$options": "i"}}
        ]
    }
    
    if not archived:
        filter_query["archived"] = {"$ne": True}
    
    # Search in database
    ideas = await db.ideas.find(filter_query).sort("updated_at", -1).limit(limit).to_list(limit)
    return [Idea(**idea) for idea in ideas]

@api_router.get("/ideas/{idea_id}", response_model=Idea)
async def get_idea(idea_id: str):
    """Get a specific idea by ID"""
    idea = await db.ideas.find_one({"id": idea_id})
    if not idea:
        raise HTTPException(status_code=404, detail="Idea not found")
    return Idea(**idea)

@api_router.put("/ideas/{idea_id}", response_model=Idea)
async def update_idea(idea_id: str, idea_data: IdeaUpdate):
    """Update an existing idea"""
    # Get existing idea
    existing_idea = await db.ideas.find_one({"id": idea_id})
    if not existing_idea:
        raise HTTPException(status_code=404, detail="Idea not found")
    
    # Prepare update data
    update_data = {k: v for k, v in idea_data.dict().items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    
    # Update in database
    await db.ideas.update_one({"id": idea_id}, {"$set": update_data})
    
    # Return updated idea
    updated_idea = await db.ideas.find_one({"id": idea_id})
    return Idea(**updated_idea)

@api_router.delete("/ideas/{idea_id}")
async def archive_idea(idea_id: str):
    """Archive an idea (soft delete)"""
    result = await db.ideas.update_one(
        {"id": idea_id}, 
        {"$set": {"archived": True, "updated_at": datetime.utcnow()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Idea not found")
    
    return {"message": "Idea archived successfully"}

@api_router.post("/ideas/{idea_id}/unarchive")
async def unarchive_idea(idea_id: str):
    """Unarchive an idea"""
    result = await db.ideas.update_one(
        {"id": idea_id}, 
        {"$set": {"archived": False, "updated_at": datetime.utcnow()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Idea not found")
    
    return {"message": "Idea unarchived successfully"}

@api_router.get("/tags")
async def get_all_tags():
    """Get all unique tags from all ideas"""
    pipeline = [
        {"$match": {"archived": {"$ne": True}}},
        {"$unwind": "$tags"},
        {"$group": {"_id": "$tags", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    
    result = await db.ideas.aggregate(pipeline).to_list(100)
    tags = [{"tag": item["_id"], "count": item["count"]} for item in result]
    return tags

@api_router.get("/categories")
async def get_all_categories():
    """Get all unique categories from all ideas"""
    pipeline = [
        {"$match": {"archived": {"$ne": True}}},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    
    result = await db.ideas.aggregate(pipeline).to_list(100)
    categories = [{"category": item["_id"], "count": item["count"]} for item in result]
    return categories

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()