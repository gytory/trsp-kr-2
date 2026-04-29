from fastapi import FastAPI, HTTPException, Header, Response, Depends
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

app = FastAPI()

class CommonHeaders(BaseModel):
    User_Agent: str
    Accept_Language: str

async def get_common_headers_dependency(
    user_agent: Optional[str] = Header(None, alias="User-Agent"),
    accept_language: Optional[str] = Header(None, alias="Accept-Language")
) -> CommonHeaders:
    
    if not user_agent:
        raise HTTPException(status_code=400, detail="User-Agent header is required")
    
    if not accept_language:
        raise HTTPException(status_code=400, detail="Accept-Language header is required")
    
    return CommonHeaders(User_Agent=user_agent, Accept_Language=accept_language)

@app.get("/headers")
async def get_headers(headers: CommonHeaders = Depends(get_common_headers_dependency)):
    return {
        "User-Agent": headers.User_Agent,
        "Accept-Language": headers.Accept_Language
    }

@app.get("/info")
async def get_info(
    response: Response,
    headers: CommonHeaders = Depends(get_common_headers_dependency)
):
    current_time = datetime.now().isoformat()
    response.headers["X-Server-Time"] = current_time
    
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.User_Agent,
            "Accept-Language": headers.Accept_Language
        }
    }