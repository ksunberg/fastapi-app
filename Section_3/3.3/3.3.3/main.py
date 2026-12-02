from datetime import datetime
from typing import Annotated
from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse
from models import CommonHeaders

app = FastAPI()


@app.get("/headers")
async def get_headers(headers: Annotated[CommonHeaders, Header()]):
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language,
    }


@app.get("/info")
async def get_info(headers: Annotated[CommonHeaders, Header()]):
    response = JSONResponse(
        content={
            "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
            "headers": {
                "User-Agent": headers.user_agent,
                "Accept-Language": headers.accept_language,
            },
        }
    )
    response.headers["X-Server-Time"] = datetime.now().isoformat(timespec="seconds")
    return response

