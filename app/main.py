"""The API. It checks a message and forgets it: nothing is stored or logged."""
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from app.limiter import Limiter, visitor_id
from app.second_look import Gemini, Model, second_look
from app.signs import find_signs, is_mostly_english_letters, overall_level, sort_signs

WEB = Path(__file__).parent.parent / "web" / "dist"
MAX_CHARS = 5000


class CheckRequest(BaseModel):
    message: str = Field(max_length=MAX_CHARS)
    second_look: bool = Field(False, description="Also ask Gemini. Contact details are masked first.")

    @field_validator("message")
    @classmethod
    def not_empty(cls, message: str) -> str:
        if not message.strip():
            raise ValueError("The message is empty")
        return message


class Quote(BaseModel):
    start: int
    end: int
    text: str


class Sign(BaseModel):
    id: str
    level: Literal["low", "medium", "high"]
    source: Literal["mohre", "u.ae", "general"]
    found_by: Literal["rules", "gemini"]
    quotes: list[Quote]


class CheckResult(BaseModel):
    level: Literal["none", "low", "medium", "high"] = Field(description="none means nothing was found, not safe")
    signs: list[Sign]
    readable: bool = Field(description="False when the message is mostly not in English letters")
    second_look: Literal["not_asked", "done", "unavailable"]


def create_app(model: Model | None = None, limiter: Limiter | None = None) -> FastAPI:
    limiter = limiter or Limiter(per_visitor_hour=10, per_day=200)
    app = FastAPI(title="UAE Job Scam Checker", description="Shows warning signs in a job message.")

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, error: RequestValidationError):
        # FastAPI's default answer repeats the input, which here is a private message.
        return JSONResponse({"detail": f"Send a message of 1 to {MAX_CHARS} characters."}, status_code=422)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/config")
    def config():
        return {"second_look": model is not None, "max_chars": MAX_CHARS}

    @app.post("/api/check")
    def check(body: CheckRequest, request: Request) -> CheckResult:
        signs = find_signs(body.message)
        status = "not_asked"
        if body.second_look:
            extra = None
            if model and limiter.allow(visitor_id(request)):
                extra = second_look(body.message, {s["id"] for s in signs}, model)
            status = "unavailable" if extra is None else "done"
            signs = sort_signs(signs + (extra or []))
        return CheckResult(
            level=overall_level(signs),
            signs=signs,
            readable=is_mostly_english_letters(body.message),
            second_look=status,
        )

    if WEB.is_dir():
        app.mount("/", StaticFiles(directory=WEB, html=True))
    return app


load_dotenv()
_key = os.getenv("GEMINI_API_KEY", "")
app = create_app(Gemini(_key, os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite") if _key else None)
