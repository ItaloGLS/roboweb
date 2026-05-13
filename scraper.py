from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from main import RoboVarre
import os
import uvicorn
from dotenv import load_dotenv
import asyncio
import logging

load_dotenv()

app = FastAPI(title="ROBOVARRE - Assistente de Editais")
templates = Jinja2Templates(directory="templates")

# Initialize RoboVarre
def get_robo():
    api_key = os.getenv("GOOGLE_API_KEY")
    return RoboVarre(api_key=api_key)

@app.get("/", response_class=HTMLResponse)
async def read_item(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html", 
        context={
            "results": None,
            "query": "",
            "count": 0,
            "only_open": True,
            "warning_message": None,
        }
    )

@app.post("/search", response_class=HTMLResponse)
async def search(request: Request):
    form = await request.form()
    tema = form.get("query", "geral")
    apenas_abertos = form.get("only_open") == "True" or form.get("only_open") == "on"
    robo = get_robo()
    warning_message = None

    try:
        eventos = await asyncio.wait_for(
            robo.run(tema, apenas_abertos),
            timeout=120.0
        )
    except asyncio.TimeoutError:
        logging.warning("Timeout total na busca da IA.")
        eventos = []
        warning_message = "A busca excedeu o tempo limite. Tente um tema mais específico ou repita em instantes."
    except Exception as e:
        logging.exception("Falha ao processar a busca.")
        eventos = []
        warning_message = f"Falha ao processar a busca: {e}"

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "results": eventos,
            "query": tema,
            "count": len(eventos),
            "only_open": apenas_abertos,
            "warning_message": warning_message or robo.last_warning,
        }
    )

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
