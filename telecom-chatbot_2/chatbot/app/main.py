import uvicorn
from fastapi import FastAPI
from chatbot.app.api.chat_routes import router as chat_router
from chatbot.app.db.database import init_db
from chatbot.app.config.settings import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="A customer support chatbot for telecom users, managing balance queries and bills."
)

@app.on_event("startup")
def startup_event():
    # Make sure tables are created in sqlite DB
    init_db()
    print("Database tables initialized successfully.")

# Mount API routes
app.include_router(chat_router, prefix="/api", tags=["Chat"])

@app.get("/")
def read_root():
    return {"message": f"Welcome to the {settings.PROJECT_NAME} API. Access /docs for API documentation."}

if __name__ == "__main__":
    uvicorn.run("chatbot.app.main:app", host="127.0.0.1", port=8000, reload=True)
