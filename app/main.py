from fastapi import FastAPI
from app import api_wallet

app = FastAPI()
app.include_router(api_wallet.router)
