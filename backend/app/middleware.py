from fastapi import FastAPI, Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
import re
import logging

logger = logging.getLogger("uvicorn.access")

class SecurityMiddleware(BaseHTTPMiddleware):
    SQLI_PATTERN = re.compile(
        r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|--|;)\b)", re.IGNORECASE
    )
    MAX_BODY_SIZE = 1024 * 1024  # 1 MB

    async def dispatch(self, request: Request, call_next):
        # Ограничение размера тела запроса
        body = await request.body()
        if len(body) > self.MAX_BODY_SIZE:
            logger.warning(f"Request body too large from {request.client.host}")
            raise HTTPException(status_code=413, detail="Request body too large")

        # Проверка query-параметров на SQL ключевые слова
        for key, value in request.query_params.items():
            if self.SQLI_PATTERN.search(value):
                logger.warning(f"Potential SQL injection attempt: {value} from {request.client.host}")
                raise HTTPException(status_code=400, detail="Bad request")

        # Проверка заголовков (например, отсутствие XSS)
        if "<script" in str(request.headers).lower():
            raise HTTPException(status_code=400, detail="Suspicious header content")

        response = await call_next(request)
        return response

