from fastapi import FastAPI
from .database import Base, engine

# Import Routers
from .auth import router as auth_router
from .routers.authors import router as authors_router
from .routers.books import router as books_router
from .routers.borrow import router as borrow_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Library Management API",
    description="RESTful API for Library system with Authentication, Role Authorization, and Borrow/Return workflow.",
    version="1.0.0"
)

@app.get("/health")
def health_check():
    return {"status": "running", "message": "API is okay"}

# Register Routers
app.include_router(auth_router)
app.include_router(authors_router)
app.include_router(books_router)
app.include_router(borrow_router)
