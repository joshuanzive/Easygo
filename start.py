import os
import subprocess
import sys
import time
import asyncio
import httpx
import uvicorn
import websockets
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import Response

# Ensure the root directory (/app) is in Python's module search path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Import FastAPI webhook app safely without crashing if the filename differs
try:
    from webhook_server import app
except ModuleNotFoundError:
    try:
        from mpesa_webhook import app
    except ModuleNotFoundError:
        print("WARNING: Neither webhook_server.py nor mpesa_webhook.py found. Starting proxy only.")
        app = FastAPI()

STREAMLIT_PORT = 8501
STREAMLIT_BASE = f"http://127.0.0.1:{STREAMLIT_PORT}"
STREAMLIT_WS_BASE = f"ws://127.0.0.1:{STREAMLIT_PORT}"

# Auto-detect Streamlit entry file if STREAMLIT_ENTRY is not explicitly set
default_entry = "app.py" if os.path.exists(os.path.join(BASE_DIR, "app.py")) else "streamlit_app.py"
STREAMLIT_ENTRY = os.getenv("STREAMLIT_ENTRY", default_entry)

HOP_BY_HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
}


def start_streamlit_subprocess() -> subprocess.Popen:
    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        STREAMLIT_ENTRY,
        "--server.port",
        str(STREAMLIT_PORT),
        "--server.address",
        "127.0.0.1",
        "--server.headless",
        "true",
        "--server.enableCORS",
        "false",
        "--server.enableXsrfProtection",
        "false",
    ]
    return subprocess.Popen(cmd, cwd=BASE_DIR)


# Proxy Streamlit WebSocket (_stcore/stream)
@app.websocket("/{full_path:path}")
async def proxy_streamlit_ws(websocket: WebSocket, full_path: str):
    await websocket.accept()
    query = websocket.url.query
    target_url = f"{STREAMLIT_WS_BASE}/{full_path}" + (f"?{query}" if query else "")

    subprotocols = websocket.headers.get("sec-websocket-protocol")
    proto_list = [p.strip() for p in subprotocols.split(",")] if subprotocols else None

    try:
        async with websockets.connect(
            target_url,
            subprotocols=proto_list,
            max_size=None,
        ) as backend_ws:

            async def client_to_backend():
                try:
                    while True:
                        msg = await websocket.receive()
                        if "text" in msg and msg["text"] is not None:
                            await backend_ws.send(msg["text"])
                        elif "bytes" in msg and msg["bytes"] is not None:
                            await backend_ws.send(msg["bytes"])
                        elif msg.get("type") == "websocket.disconnect":
                            break
                except WebSocketDisconnect:
                    pass

            async def backend_to_client():
                try:
                    async for msg in backend_ws:
                        if isinstance(msg, bytes):
                            await websocket.send_bytes(msg)
                        else:
                            await websocket.send_text(msg)
                except Exception:
                    pass

            done, pending = await asyncio.wait(
                [
                    asyncio.create_task(client_to_backend()),
                    asyncio.create_task(backend_to_client()),
                ],
                return_when=asyncio.FIRST_COMPLETED,
            )
            for task in pending:
                task.cancel()
    except Exception:
        try:
            await websocket.close()
        except Exception:
            pass


# Proxy all non-webhook HTTP requests to Streamlit
@app.api_route(
    "/{full_path:path}",
    methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"],
)
async def proxy_streamlit_http(request: Request, full_path: str):
    query = request.url.query
    target_url = f"{STREAMLIT_BASE}/{full_path}" + (f"?{query}" if query else "")

    headers = {
        k: v for k, v in request.headers.items() if k.lower() not in HOP_BY_HOP_HEADERS
    }
    body = await request.body()

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body,
            follow_redirects=False,
        )

    resp_headers = {
        k: v for k, v in resp.headers.items() if k.lower() not in HOP_BY_HOP_HEADERS
    }
    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers=resp_headers,
    )


if __name__ == "__main__":
    st_proc = start_streamlit_subprocess()
    time.sleep(3)  # Give Streamlit a moment to bind to 127.0.0.1:8501
    port = int(os.getenv("PORT", "8080"))
    try:
        uvicorn.run(app, host="0.0.0.0", port=port)
    finally:
        st_proc.terminate()
