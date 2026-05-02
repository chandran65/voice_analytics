from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

from api.routes import agent, analytics, conversation, misc

app = FastAPI()

V1_PREFIX = "/api/v1"
app.include_router(agent.router, prefix=V1_PREFIX)
app.include_router(conversation.router, prefix=V1_PREFIX)
app.include_router(misc.router, prefix=V1_PREFIX)
app.include_router(analytics.router, prefix=V1_PREFIX)
