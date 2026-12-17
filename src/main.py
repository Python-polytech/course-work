from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from .routers import router

app = FastAPI(title="Reed-Solomon API", version="1.0.0", description="RS(255,223) codec over GF(2^8)")
app.include_router(router)

@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(status_code=404, content={"detail": "Маршрут не найден"})
