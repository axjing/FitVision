"""WebSocket video stream handler."""

from __future__ import annotations

import time

from fastapi import WebSocket

from backend.services.inference_service import inference_service


async def handle_inference_websocket(websocket: WebSocket) -> None:
    """Handle a real-time inference WebSocket connection.

    Protocol:
    - Client sends: base64-encoded JPEG frame (string)
    - Server returns: JSON with keypoints, action, count, score
    """
    await websocket.accept()

    inference_service.reset()
    start_time = time.time()

    try:
        while True:
            data = await websocket.receive_text()

            # Special commands
            if data == "reset":
                inference_service.reset()
                await websocket.send_json({"status": "reset"})
                continue
            if data == "ping":
                await websocket.send_json({"status": "pong"})
                continue

            result = inference_service.process_base64_frame(data)
            await websocket.send_json(result)

    except Exception:
        pass
    finally:
        await websocket.close()
