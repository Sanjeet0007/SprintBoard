# from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from dotenv import load_dotenv
# from starlette.middleware.cors import CORSMiddleware
# from motor.motor_asyncio import AsyncIOMotorClient
# import os
# import logging
# from pathlib import Path
# from pydantic import BaseModel, Field, ConfigDict, EmailStr
# from typing import List, Optional
# import uuid
# from datetime import datetime, timezone, timedelta
# import bcrypt
# import jwt
# import socketio

# ROOT_DIR = Path(__file__).parent
# load_dotenv(ROOT_DIR / '.env')

# # MongoDB connection
# mongo_url = os.environ['MONGO_URL']
# client = AsyncIOMotorClient(mongo_url)
# db = client[os.environ['DB_NAME']]

# # JWT Configuration
# SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
# ALGORITHM = "HS256"
# ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# # Socket.IO setup
# sio = socketio.AsyncServer(
#     async_mode='asgi',
#     cors_allowed_origins='*',
#     logger=True,
#     engineio_logger=True
# )

# # Create the main app
# app = FastAPI()
# api_router = APIRouter(prefix="/api")
# security = HTTPBearer()

# # Configure logging
# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
# )
# logger = logging.getLogger(__name__)

# # ============ MODELS ============

# class User(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     email: EmailStr
#     name: str
#     avatar: Optional[str] = None
#     role: str = "member"  # admin, manager, member
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# class UserCreate(BaseModel):
#     email: EmailStr
#     name: str
#     password: str

# class UserLogin(BaseModel):
#     email: EmailStr
#     password: str

# class TokenResponse(BaseModel):
#     token: str
#     user: User

# class Project(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     name: str
#     key: str
#     description: Optional[str] = None
#     owner_id: str
#     members: List[str] = []
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
#     updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# class ProjectCreate(BaseModel):
#     name: str
#     key: str
#     description: Optional[str] = None

# class Task(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     project_id: str
#     title: str
#     description: Optional[str] = None
#     status: str = "todo"  # todo, in_progress, review, done
#     priority: str = "medium"  # low, medium, high, urgent
#     assignee_id: Optional[str] = None
#     reporter_id: str
#     labels: List[str] = []
#     due_date: Optional[str] = None
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
#     updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# class TaskCreate(BaseModel):
#     project_id: str
#     title: str
#     description: Optional[str] = None
#     status: Optional[str] = "todo"
#     priority: Optional[str] = "medium"
#     assignee_id: Optional[str] = None
#     labels: Optional[List[str]] = []
#     due_date: Optional[str] = None

# class TaskUpdate(BaseModel):
#     title: Optional[str] = None
#     description: Optional[str] = None
#     status: Optional[str] = None
#     priority: Optional[str] = None
#     assignee_id: Optional[str] = None
#     labels: Optional[List[str]] = None
#     due_date: Optional[str] = None

# class Notification(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     user_id: str
#     type: str
#     message: str
#     read: bool = False
#     link: Optional[str] = None
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# # ============ HELPER FUNCTIONS ============

# def hash_password(password: str) -> str:
#     return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# def verify_password(plain_password: str, hashed_password: str) -> bool:
#     return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# def create_access_token(data: dict) -> str:
#     to_encode = data.copy()
#     expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
#     to_encode.update({"exp": expire})
#     return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
#     try:
#         token = credentials.credentials
#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#         user_id: str = payload.get("sub")
#         if user_id is None:
#             raise HTTPException(status_code=401, detail="Invalid token")
        
#         user_doc = await db.users.find_one({"id": user_id}, {"_id": 0})
#         if user_doc is None:
#             raise HTTPException(status_code=401, detail="User not found")
        
#         if isinstance(user_doc.get('created_at'), str):
#             user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
        
#         return User(**user_doc)
#     except jwt.ExpiredSignatureError:
#         raise HTTPException(status_code=401, detail="Token expired")
#     except jwt.JWTError:
#         raise HTTPException(status_code=401, detail="Invalid token")

# async def create_notification(user_id: str, notification_type: str, message: str, link: Optional[str] = None):
#     notification = Notification(
#         user_id=user_id,
#         type=notification_type,
#         message=message,
#         link=link
#     )
#     doc = notification.model_dump()
#     doc['created_at'] = doc['created_at'].isoformat()
#     await db.notifications.insert_one(doc)
#     # Emit real-time notification
#     await sio.emit('notification', doc, room=user_id)

# # ============ AUTH ROUTES ============

# @api_router.post("/auth/register", response_model=TokenResponse)
# async def register(user_data: UserCreate):
#     # Check if user exists
#     existing = await db.users.find_one({"email": user_data.email})
#     if existing:
#         raise HTTPException(status_code=400, detail="Email already registered")
    
#     # Create user
#     hashed_pw = hash_password(user_data.password)
#     user = User(
#         email=user_data.email,
#         name=user_data.name,
#         avatar=f"https://ui-avatars.com/api/?name={user_data.name}&background=3b82f6&color=fff"
#     )
    
#     user_doc = user.model_dump()
#     user_doc['password_hash'] = hashed_pw
#     user_doc['created_at'] = user_doc['created_at'].isoformat()
    
#     await db.users.insert_one(user_doc)
    
#     # Create token
#     token = create_access_token({"sub": user.id})
    
#     return TokenResponse(token=token, user=user)

# @api_router.post("/auth/login", response_model=TokenResponse)
# async def login(credentials: UserLogin):
#     user_doc = await db.users.find_one({"email": credentials.email})
#     if not user_doc or not verify_password(credentials.password, user_doc['password_hash']):
#         raise HTTPException(status_code=401, detail="Invalid credentials")
    
#     if isinstance(user_doc.get('created_at'), str):
#         user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
#     user = User(**{k: v for k, v in user_doc.items() if k != 'password_hash'})
#     token = create_access_token({"sub": user.id})
    
#     return TokenResponse(token=token, user=user)

# @api_router.get("/auth/me", response_model=User)
# async def get_me(current_user: User = Depends(get_current_user)):
#     return current_user

# # ============ PROJECT ROUTES ============

# @api_router.get("/projects", response_model=List[Project])
# async def get_projects(current_user: User = Depends(get_current_user)):
#     projects = await db.projects.find(
#         {"$or": [{"owner_id": current_user.id}, {"members": current_user.id}]},
#         {"_id": 0}
#     ).to_list(1000)
    
#     for proj in projects:
#         if isinstance(proj.get('created_at'), str):
#             proj['created_at'] = datetime.fromisoformat(proj['created_at'])
#         if isinstance(proj.get('updated_at'), str):
#             proj['updated_at'] = datetime.fromisoformat(proj['updated_at'])
    
#     return projects

# @api_router.post("/projects", response_model=Project)
# async def create_project(project_data: ProjectCreate, current_user: User = Depends(get_current_user)):
#     # Check if key exists
#     existing = await db.projects.find_one({"key": project_data.key.upper()})
#     if existing:
#         raise HTTPException(status_code=400, detail="Project key already exists")
    
#     project = Project(
#         name=project_data.name,
#         key=project_data.key.upper(),
#         description=project_data.description,
#         owner_id=current_user.id,
#         members=[current_user.id]
#     )
    
#     doc = project.model_dump()
#     doc['created_at'] = doc['created_at'].isoformat()
#     doc['updated_at'] = doc['updated_at'].isoformat()
    
#     await db.projects.insert_one(doc)
#     await sio.emit('project_created', doc, room='global')
    
#     return project

# @api_router.get("/projects/{project_id}", response_model=Project)
# async def get_project(project_id: str, current_user: User = Depends(get_current_user)):
#     project_doc = await db.projects.find_one({"id": project_id}, {"_id": 0})
#     if not project_doc:
#         raise HTTPException(status_code=404, detail="Project not found")
    
#     if isinstance(project_doc.get('created_at'), str):
#         project_doc['created_at'] = datetime.fromisoformat(project_doc['created_at'])
#     if isinstance(project_doc.get('updated_at'), str):
#         project_doc['updated_at'] = datetime.fromisoformat(project_doc['updated_at'])
    
#     return Project(**project_doc)

# # ============ TASK ROUTES ============

# @api_router.get("/projects/{project_id}/tasks", response_model=List[Task])
# async def get_tasks(project_id: str, current_user: User = Depends(get_current_user)):
#     tasks = await db.tasks.find({"project_id": project_id}, {"_id": 0}).to_list(1000)
    
#     for task in tasks:
#         if isinstance(task.get('created_at'), str):
#             task['created_at'] = datetime.fromisoformat(task['created_at'])
#         if isinstance(task.get('updated_at'), str):
#             task['updated_at'] = datetime.fromisoformat(task['updated_at'])
    
#     return tasks

# @api_router.post("/tasks", response_model=Task)
# async def create_task(task_data: TaskCreate, current_user: User = Depends(get_current_user)):
#     task = Task(
#         project_id=task_data.project_id,
#         title=task_data.title,
#         description=task_data.description,
#         status=task_data.status or "todo",
#         priority=task_data.priority or "medium",
#         assignee_id=task_data.assignee_id,
#         reporter_id=current_user.id,
#         labels=task_data.labels or [],
#         due_date=task_data.due_date
#     )
    
#     doc = task.model_dump()
#     doc['created_at'] = doc['created_at'].isoformat()
#     doc['updated_at'] = doc['updated_at'].isoformat()
    
#     await db.tasks.insert_one(doc)
    
#     # Notify assignee
#     if task.assignee_id and task.assignee_id != current_user.id:
#         await create_notification(
#             task.assignee_id,
#             "task_assigned",
#             f"{current_user.name} assigned you a task: {task.title}",
#             f"/projects/{task.project_id}"
#         )
    
#     await sio.emit('task_created', doc, room=task.project_id)
    
#     return task

# @api_router.patch("/tasks/{task_id}", response_model=Task)
# async def update_task(task_id: str, update_data: TaskUpdate, current_user: User = Depends(get_current_user)):
#     task_doc = await db.tasks.find_one({"id": task_id})
#     if not task_doc:
#         raise HTTPException(status_code=404, detail="Task not found")
    
#     update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
#     update_dict['updated_at'] = datetime.now(timezone.utc).isoformat()
    
#     await db.tasks.update_one({"id": task_id}, {"$set": update_dict})
    
#     updated_doc = await db.tasks.find_one({"id": task_id}, {"_id": 0})
#     if isinstance(updated_doc.get('created_at'), str):
#         updated_doc['created_at'] = datetime.fromisoformat(updated_doc['created_at'])
#     if isinstance(updated_doc.get('updated_at'), str):
#         updated_doc['updated_at'] = datetime.fromisoformat(updated_doc['updated_at'])
    
#     # Notify on status change
#     if 'status' in update_dict and task_doc.get('assignee_id'):
#         await create_notification(
#             task_doc['assignee_id'],
#             "task_updated",
#             f"Task status changed to {update_dict['status']}: {task_doc['title']}",
#             f"/projects/{task_doc['project_id']}"
#         )
    
#     await sio.emit('task_updated', updated_doc, room=task_doc['project_id'])
    
#     return Task(**updated_doc)

# @api_router.delete("/tasks/{task_id}")
# async def delete_task(task_id: str, current_user: User = Depends(get_current_user)):
#     task_doc = await db.tasks.find_one({"id": task_id})
#     if not task_doc:
#         raise HTTPException(status_code=404, detail="Task not found")
    
#     await db.tasks.delete_one({"id": task_id})
#     await sio.emit('task_deleted', {"id": task_id}, room=task_doc['project_id'])
    
#     return {"message": "Task deleted"}

# # ============ USER ROUTES ============

# @api_router.get("/users", response_model=List[User])
# async def get_users(current_user: User = Depends(get_current_user)):
#     users = await db.users.find({}, {"_id": 0, "password_hash": 0}).to_list(1000)
    
#     for user in users:
#         if isinstance(user.get('created_at'), str):
#             user['created_at'] = datetime.fromisoformat(user['created_at'])
    
#     return users

# # ============ NOTIFICATION ROUTES ============

# @api_router.get("/notifications", response_model=List[Notification])
# async def get_notifications(current_user: User = Depends(get_current_user)):
#     notifications = await db.notifications.find(
#         {"user_id": current_user.id},
#         {"_id": 0}
#     ).sort("created_at", -1).limit(50).to_list(50)
    
#     for notif in notifications:
#         if isinstance(notif.get('created_at'), str):
#             notif['created_at'] = datetime.fromisoformat(notif['created_at'])
    
#     return notifications

# @api_router.patch("/notifications/{notification_id}/read")
# async def mark_notification_read(notification_id: str, current_user: User = Depends(get_current_user)):
#     await db.notifications.update_one(
#         {"id": notification_id, "user_id": current_user.id},
#         {"$set": {"read": True}}
#     )
#     return {"message": "Notification marked as read"}

# # ============ ANALYTICS ROUTES ============

# @api_router.get("/projects/{project_id}/analytics")
# async def get_analytics(project_id: str, current_user: User = Depends(get_current_user)):
#     tasks = await db.tasks.find({"project_id": project_id}, {"_id": 0}).to_list(1000)
    
#     total_tasks = len(tasks)
#     status_distribution = {}
#     priority_distribution = {}
    
#     for task in tasks:
#         status = task.get('status', 'todo')
#         priority = task.get('priority', 'medium')
#         status_distribution[status] = status_distribution.get(status, 0) + 1
#         priority_distribution[priority] = priority_distribution.get(priority, 0) + 1
    
#     return {
#         "total_tasks": total_tasks,
#         "status_distribution": status_distribution,
#         "priority_distribution": priority_distribution,
#         "completion_rate": (status_distribution.get('done', 0) / total_tasks * 100) if total_tasks > 0 else 0
#     }

# # ============ SOCKET.IO EVENTS ============

# @sio.event
# async def connect(sid, environ):
#     logger.info(f"Client connected: {sid}")
#     await sio.emit('connected', {'sid': sid}, room=sid)

# @sio.event
# async def disconnect(sid):
#     logger.info(f"Client disconnected: {sid}")

# @sio.event
# async def join_project(sid, data):
#     project_id = data.get('project_id')
#     if project_id:
#         await sio.enter_room(sid, project_id)
#         logger.info(f"Client {sid} joined project {project_id}")

# @sio.event
# async def leave_project(sid, data):
#     project_id = data.get('project_id')
#     if project_id:
#         await sio.leave_room(sid, project_id)
#         logger.info(f"Client {sid} left project {project_id}")

# @sio.event
# async def join_user_room(sid, data):
#     user_id = data.get('user_id')
#     if user_id:
#         await sio.enter_room(sid, user_id)
#         logger.info(f"Client {sid} joined user room {user_id}")

# # Include router
# app.include_router(api_router)

# # Add CORS middleware
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# @app.on_event("shutdown")
# async def shutdown_db_client():
#     client.close()

# # Properly mount Socket.IO without breaking CORS
# app = socketio.ASGIApp(sio, other_asgi_app=app)
# server.py (final fixed)
from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt
import socketio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# -------------------------
# Configuration & Clients
# -------------------------
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'test_database')
SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# MongoDB
client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

# Socket.IO server (we let FastAPI CORS middleware control origins)
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins=True, logger=True, engineio_logger=True)

# FastAPI app and router
fastapi_app = FastAPI()
api_router = APIRouter(prefix="/api")
security = HTTPBearer()

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# -------------------------
# Models
# -------------------------
class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    name: str
    avatar: Optional[str] = None
    role: str = "member"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    token: str
    user: User

class Project(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    key: str
    description: Optional[str] = None
    owner_id: str
    members: List[str] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProjectCreate(BaseModel):
    name: str
    key: str
    description: Optional[str] = None

class Task(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    project_id: str
    title: str
    description: Optional[str] = None
    status: str = "todo"
    priority: str = "medium"
    assignee_id: Optional[str] = None
    reporter_id: str
    labels: List[str] = []
    due_date: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TaskCreate(BaseModel):
    project_id: str
    title: str
    description: Optional[str] = None
    status: Optional[str] = "todo"
    priority: Optional[str] = "medium"
    assignee_id: Optional[str] = None
    labels: Optional[List[str]] = []
    due_date: Optional[str] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assignee_id: Optional[str] = None
    labels: Optional[List[str]] = None
    due_date: Optional[str] = None

class Notification(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    type: str
    message: str
    read: bool = False
    link: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# -------------------------
# Helpers
# -------------------------
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        user_doc = await db.users.find_one({"id": user_id}, {"_id": 0})
        if user_doc is None:
            raise HTTPException(status_code=401, detail="User not found")
        if isinstance(user_doc.get('created_at'), str):
            user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
        return User(**user_doc)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

async def create_notification(user_id: str, notification_type: str, message: str, link: Optional[str] = None):
    notification = Notification(
        user_id=user_id,
        type=notification_type,
        message=message,
        link=link
    )
    doc = notification.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.notifications.insert_one(doc)
    await sio.emit('notification', doc, room=user_id)

# -------------------------
# Auth routes
# -------------------------
@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_pw = hash_password(user_data.password)
    user = User(
        email=user_data.email,
        name=user_data.name,
        avatar=f"https://ui-avatars.com/api/?name={user_data.name}&background=3b82f6&color=fff"
    )
    user_doc = user.model_dump()
    user_doc['password_hash'] = hashed_pw
    user_doc['created_at'] = user_doc['created_at'].isoformat()
    await db.users.insert_one(user_doc)
    token = create_access_token({"sub": user.id})
    return TokenResponse(token=token, user=user)

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user_doc = await db.users.find_one({"email": credentials.email})
    if not user_doc or not verify_password(credentials.password, user_doc.get('password_hash', '')):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if isinstance(user_doc.get('created_at'), str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    user = User(**{k: v for k, v in user_doc.items() if k != 'password_hash'})
    token = create_access_token({"sub": user.id})
    return TokenResponse(token=token, user=user)

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

# -------------------------
# Projects
# -------------------------
@api_router.get("/projects", response_model=List[Project])
async def get_projects(current_user: User = Depends(get_current_user)):
    projects = await db.projects.find(
        {"$or": [{"owner_id": current_user.id}, {"members": current_user.id}]},
        {"_id": 0}
    ).to_list(1000)
    for proj in projects:
        if isinstance(proj.get('created_at'), str):
            proj['created_at'] = datetime.fromisoformat(proj['created_at'])
        if isinstance(proj.get('updated_at'), str):
            proj['updated_at'] = datetime.fromisoformat(proj['updated_at'])
    return projects

@api_router.post("/projects", response_model=Project)
async def create_project(project_data: ProjectCreate, current_user: User = Depends(get_current_user)):
    existing = await db.projects.find_one({"key": project_data.key.upper()})
    if existing:
        raise HTTPException(status_code=400, detail="Project key already exists")
    project = Project(
        name=project_data.name,
        key=project_data.key.upper(),
        description=project_data.description,
        owner_id=current_user.id,
        members=[current_user.id]
    )
    doc = project.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['updated_at'] = doc['updated_at'].isoformat()
    await db.projects.insert_one(doc)
    await sio.emit('project_created', doc, room='global')
    return project

@api_router.get("/projects/{project_id}", response_model=Project)
async def get_project(project_id: str, current_user: User = Depends(get_current_user)):
    project_doc = await db.projects.find_one({"id": project_id}, {"_id": 0})
    if not project_doc:
        raise HTTPException(status_code=404, detail="Project not found")
    if isinstance(project_doc.get('created_at'), str):
        project_doc['created_at'] = datetime.fromisoformat(project_doc['created_at'])
    if isinstance(project_doc.get('updated_at'), str):
        project_doc['updated_at'] = datetime.fromisoformat(project_doc['updated_at'])
    return Project(**project_doc)

# -------------------------
# Tasks
# -------------------------
@api_router.get("/projects/{project_id}/tasks", response_model=List[Task])
async def get_tasks(project_id: str, current_user: User = Depends(get_current_user)):
    tasks = await db.tasks.find({"project_id": project_id}, {"_id": 0}).to_list(1000)
    for task in tasks:
        if isinstance(task.get('created_at'), str):
            task['created_at'] = datetime.fromisoformat(task['created_at'])
        if isinstance(task.get('updated_at'), str):
            task['updated_at'] = datetime.fromisoformat(task['updated_at'])
    return tasks

@api_router.post("/tasks", response_model=Task)
async def create_task(task_data: TaskCreate, current_user: User = Depends(get_current_user)):
    task = Task(
        project_id=task_data.project_id,
        title=task_data.title,
        description=task_data.description,
        status=task_data.status or "todo",
        priority=task_data.priority or "medium",
        assignee_id=task_data.assignee_id,
        reporter_id=current_user.id,
        labels=task_data.labels or [],
        due_date=task_data.due_date
    )
    doc = task.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['updated_at'] = doc['updated_at'].isoformat()
    await db.tasks.insert_one(doc)
    if task.assignee_id and task.assignee_id != current_user.id:
        await create_notification(
            task.assignee_id,
            "task_assigned",
            f"{current_user.name} assigned you a task: {task.title}",
            f"/projects/{task.project_id}"
        )
    await sio.emit('task_created', doc, room=task.project_id)
    return task

@api_router.patch("/tasks/{task_id}", response_model=Task)
async def update_task(task_id: str, update_data: TaskUpdate, current_user: User = Depends(get_current_user)):
    task_doc = await db.tasks.find_one({"id": task_id})
    if not task_doc:
        raise HTTPException(status_code=404, detail="Task not found")
    update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
    update_dict['updated_at'] = datetime.now(timezone.utc).isoformat()
    await db.tasks.update_one({"id": task_id}, {"$set": update_dict})
    updated_doc = await db.tasks.find_one({"id": task_id}, {"_id": 0})
    if isinstance(updated_doc.get('created_at'), str):
        updated_doc['created_at'] = datetime.fromisoformat(updated_doc['created_at'])
    if isinstance(updated_doc.get('updated_at'), str):
        updated_doc['updated_at'] = datetime.fromisoformat(updated_doc['updated_at'])
    if 'status' in update_dict and task_doc.get('assignee_id'):
        await create_notification(
            task_doc['assignee_id'],
            "task_updated",
            f"Task status changed to {update_dict['status']}: {task_doc['title']}",
            f"/projects/{task_doc['project_id']}"
        )
    await sio.emit('task_updated', updated_doc, room=task_doc['project_id'])
    return Task(**updated_doc)

@api_router.delete("/tasks/{task_id}")
async def delete_task(task_id: str, current_user: User = Depends(get_current_user)):
    task_doc = await db.tasks.find_one({"id": task_id})
    if not task_doc:
        raise HTTPException(status_code=404, detail="Task not found")
    await db.tasks.delete_one({"id": task_id})
    await sio.emit('task_deleted', {"id": task_id}, room=task_doc['project_id'])
    return {"message": "Task deleted"}

# -------------------------
# Users & Notifications
# -------------------------
@api_router.get("/users", response_model=List[User])
async def get_users(current_user: User = Depends(get_current_user)):
    users = await db.users.find({}, {"_id": 0, "password_hash": 0}).to_list(1000)
    for user in users:
        if isinstance(user.get('created_at'), str):
            user['created_at'] = datetime.fromisoformat(user['created_at'])
    return users

@api_router.get("/notifications", response_model=List[Notification])
async def get_notifications(current_user: User = Depends(get_current_user)):
    notifications = await db.notifications.find(
        {"user_id": current_user.id},
        {"_id": 0}
    ).sort("created_at", -1).limit(50).to_list(50)
    for notif in notifications:
        if isinstance(notif.get('created_at'), str):
            notif['created_at'] = datetime.fromisoformat(notif['created_at'])
    return notifications

@api_router.patch("/notifications/{notification_id}/read")
async def mark_notification_read(notification_id: str, current_user: User = Depends(get_current_user)):
    await db.notifications.update_one(
        {"id": notification_id, "user_id": current_user.id},
        {"$set": {"read": True}}
    )
    return {"message": "Notification marked as read"}

# -------------------------
# Analytics
# -------------------------
@api_router.get("/projects/{project_id}/analytics")
async def get_analytics(project_id: str, current_user: User = Depends(get_current_user)):
    tasks = await db.tasks.find({"project_id": project_id}, {"_id": 0}).to_list(1000)
    total_tasks = len(tasks)
    status_distribution = {}
    priority_distribution = {}
    for task in tasks:
        status = task.get('status', 'todo')
        priority = task.get('priority', 'medium')
        status_distribution[status] = status_distribution.get(status, 0) + 1
        priority_distribution[priority] = priority_distribution.get(priority, 0) + 1
    return {
        "total_tasks": total_tasks,
        "status_distribution": status_distribution,
        "priority_distribution": priority_distribution,
        "completion_rate": (status_distribution.get('done', 0) / total_tasks * 100) if total_tasks > 0 else 0
    }

# -------------------------
# Socket.IO events
# -------------------------
@sio.event
async def connect(sid, environ):
    logger.info(f"Client connected: {sid}")
    await sio.emit('connected', {'sid': sid}, room=sid)

@sio.event
async def disconnect(sid):
    logger.info(f"Client disconnected: {sid}")

@sio.event
async def join_project(sid, data):
    project_id = data.get('project_id')
    if project_id:
        await sio.enter_room(sid, project_id)
        logger.info(f"Client {sid} joined project {project_id}")

@sio.event
async def leave_project(sid, data):
    project_id = data.get('project_id')
    if project_id:
        await sio.leave_room(sid, project_id)
        logger.info(f"Client {sid} left project {project_id}")

@sio.event
async def join_user_room(sid, data):
    user_id = data.get('user_id')
    if user_id:
        await sio.enter_room(sid, user_id)
        logger.info(f"Client {sid} joined user room {user_id}")

# -------------------------
# Mounting, middleware and final app
# -------------------------
# Include API router
fastapi_app.include_router(api_router)

# CORS setup (read from env; default allow localhost:3000)
_raw_origins = os.environ.get('CORS_ORIGINS', 'http://localhost:3000')
if _raw_origins.strip() == '*' or _raw_origins.strip() == '"*"':
    allow_origins = ["*"]
else:
    allow_origins = [o.strip() for o in _raw_origins.split(',') if o.strip()]

fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@fastapi_app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

# Wrap FastAPI with Socket.IO ASGI app WITHOUT losing middleware
app = socketio.ASGIApp(socketio_server=sio, other_asgi_app=fastapi_app)
