from fastapi import FastAPI, Request, Header, HTTPException
from linebot.v3.exceptions import InvalidSignatureError
from .linebot_handler import handler  # ここでイベントハンドラを登録済み

app = FastAPI()

@app.post("/callback")
async def callback(
    request: Request,
    x_line_signature: str | None = Header(default=None, alias="X-Line-Signature"),
):
    if not x_line_signature:
        raise HTTPException(status_code=400, detail="Missing X-Line-Signature")

    body_bytes = await request.body()
    body = body_bytes.decode("utf-8")

    try:
        handler.handle(body, x_line_signature)
    except InvalidSignatureError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    return "OK"

