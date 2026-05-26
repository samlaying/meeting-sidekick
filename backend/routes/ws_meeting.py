import asyncio
import base64
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from core.container import get_container
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.websocket("/ws/meeting")
async def meeting_ws(websocket: WebSocket):
    await websocket.accept()
    container = get_container()
    pipeline = container["meeting_pipeline"]

    async def send_to_client(data: dict):
        try:
            await websocket.send_json(data)
        except Exception:
            pass

    pipeline.set_send_callback(send_to_client)

    try:
        while True:
            message = await websocket.receive_json()

            msg_type = message.get("type")

            if msg_type == "start_meeting":
                topic = message.get("payload", {}).get("topic", "")
                await pipeline.start(topic=topic)
                await websocket.send_json({
                    "type": "status",
                    "payload": {"state": "recording", "message": "会议已开始"},
                })

            elif msg_type == "stop_meeting":
                await pipeline.stop()
                await websocket.send_json({
                    "type": "status",
                    "payload": {
                        "state": "stopped",
                        "transcript": pipeline.get_full_transcript(),
                    },
                })

            elif msg_type == "audio_chunk":
                audio_b64 = message.get("data", "")
                audio_bytes = base64.b64decode(audio_b64)
                asyncio.create_task(pipeline.process_audio_chunk(audio_bytes))

            elif msg_type == "request_suggestion":
                asyncio.create_task(pipeline.request_analysis())
                await websocket.send_json({
                    "type": "status",
                    "payload": {"message": "正在分析..."},
                })

    except WebSocketDisconnect:
        logger.info("Client disconnected")
        await pipeline.stop()
