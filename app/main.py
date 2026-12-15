import logging
import uvicorn
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from starlette.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
load_dotenv()

# some fuctions we should have
from app.routes import iot, dashboard
from app.config import init_config

# logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# the configuration initialization function in app.config
init_config()

# intialize FastAPI & its configuration -> return a FastAPI-type object
def create_app() -> FastAPI:

    # intialize a new instance
    app = FastAPI(
        title="IoT Security with blockchain",
        description="Secure & verifiable IoT data transmission using Blockchain & IPFS.",
        version="1.0.0"
    )

    # middleware configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # include all routes from iot.router in the main app with new prefix 
    app.include_router(iot.router, prefix="/api/iot", tags=["IoT Devices"])
   

    # read-only endpoints for the dashboard page
    app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])

    # dashboard page (demo-ui/index.html)
    @app.get("/dashboard", include_in_schema=False)
    def dashboard_page():
        return FileResponse(Path(__file__).resolve().parent.parent / "demo-ui" / "index.html")

    # api homepage (root endpoint)
    @app.get("/")
    def root():
        return {"message": "IoT Security API is running"}

    return app

app = create_app()

if __name__ == "__main__":
    logger.info("Starting Uvicorn Server...")   
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)