# main.py
from fastapi import FastAPI
from pydantic import BaseModel
from playwright_runner import launch_playwright

app = FastAPI(title="KFC Backend", version="1.0")


class TicketData(BaseModel):
    restaurant: str
    date: str          # 23/12/2025
    time: str          # 13:48
    commande: str
    check: str
    restaurant_code: str
    email: str


RUNNING = False


@app.post("/kfc")
def receive_ticket(data: TicketData):
    global RUNNING

    if RUNNING:
        return {
            "status": "busy",
            "message": "Un ticket est déjà en cours de traitement"
        }

    print("\n📥 TICKET REÇU")
    print(data)

    RUNNING = True
    try:
        result = launch_playwright(data)
        return result
    finally:
        RUNNING = False
