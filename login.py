from fastapi import FastAPI, Cookie, Response, HTTPException
from pydantic import BaseModel
from uuid import uuid4
from typing import Optional
from itsdangerous import URLSafeTimedSerializer
import time
import json

app = FastAPI()
users = [{
  "username": "user123",
  "password": "password123",
  "user_id": str(uuid4()),
    "full_name": "John Doe",
    "email": "john@example.com"
} ]

SECRET_KEY = "my-secret-key-for-signature"
serializer = URLSafeTimedSerializer(SECRET_KEY)

sessions_db = {}

def get_user_by_username(username: str):
    for user in users:
        if user["username"] == username:
            return user
    return None
def get_user_by_id(user_id: str):
    for user in users:
        if user["user_id"] == user_id:
            return user
    return None

@app.post("/login")
async def check(name: str, password: str, response: Response):
    for user in users:
        if name == user.get('username') and password == user.get('password'):
            
            user_id = user.get('user_id')
            signed_token = serializer.dumps(user_id)
            session_token = str(uuid4())

            current_time = int(time.time())
            sessions_db[signed_token] = {
                "username": name,
                "last_activity": current_time
            }
            sessions_db[session_token] = {
                "username": name,
                "last_activity": current_time
            }
            
            
            response.set_cookie(
                key="session_token", 
                value=signed_token, 
                httponly=True,
                max_age=3600
            )
            return {"message": "OK"}
    return None

@app.get("/user")
async def get_user(session_token: Optional[str] = Cookie(default=None)):
    if not session_token or session_token not in sessions_db:
        raise HTTPException(status_code=401, detail={"message": "Unauthorized"})
    session_data = sessions_db[session_token]
    username = session_data["username"]
    last_activity = session_data["last_activity"]

    current_time = int(time.time())
    time_passed = current_time - last_activity

    if time_passed > 300:
        del sessions_db[session_token]
        raise HTTPException(status_code=401, detail={"message": "Session expired"})
    
    should_update = False
    if time_passed >= 180:
        should_update = True
        sessions_db[session_token]["last_activity"] = current_time

    try:
        user_id = serializer.loads(session_token, max_age=3600)
        
        user = get_user_by_id(user_id)
        
        if not user:
            raise HTTPException(status_code=401, detail={"message": "Unauthorized"})
        
        response_data = {
            "username": user["username"],
            "full_name": user.get("full_name", ""),
            "email": user.get("email", ""),
            "user_id": user["user_id"],
            "last_activity": last_activity,
            "time_passed_seconds": time_passed
        }
        if should_update:
            new_signed_token = serializer.dumps(user_id)
            sessions_db[new_signed_token] = sessions_db[session_token]
            del sessions_db[session_token]

            response = Response(
                    content=json.dumps(response_data),
                    media_type="application/json"
                )
            response.set_cookie(
                key="session_token",
                value=new_signed_token,
                httponly=True,
                max_age=300
            )
            return response
    except Exception:
        if session_token in sessions_db:
            username = sessions_db[session_token]
            if isinstance(username, dict):
                username = username["username"]
            user_data = get_user_by_username(username)
            if user_data:
                return {
                    "username": user_data["username"],
                    "full_name": user_data.get("full_name", ""),
                    "email": user_data.get("email", ""),
                    "user_id": user_data["user_id"]
                }
        raise HTTPException(status_code=401, detail={"message": "Unauthorized"})
