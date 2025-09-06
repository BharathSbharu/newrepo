from fastapi import FastAPI

from .routers import api


def create_app() -> FastAPI:

    application = FastAPI(title="Campus Event Management - Reporting Prototype", version="0.1.0")

    application.include_router(api.router)

    return application


app = create_app()

