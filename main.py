from fastapi import FastAPI
from routes.admin import router as admin_route
from database import Base, engine
from utils.initialise import init



app = FastAPI(
    title="FastAPI Admin Panel"
)

Base.metadata.create_all(bind=engine)

app.include_router(admin_route)

# Initialise admin
init()

@app.get(
        '/',
        tags=["Root"]
)
def root_route():
    return{
        "title":"FastAPI Admin Panel",
        "docs":"route to /docs"
    }