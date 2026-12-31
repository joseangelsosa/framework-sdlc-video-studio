"""Servidor aislado de Video Studio para la suite del visor."""
from pathlib import Path
import socket
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import uvicorn
from video_studio.web_editor.app import create_app


class PreviewServer(uvicorn.Server):
    async def startup(self, sockets=None):
        await super().startup(sockets=sockets)
        if self.started:
            print(f"VISOR_READY {sockets[0].getsockname()[1]}", flush=True)


if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        config = uvicorn.Config(create_app(), log_level="warning")
        PreviewServer(config).run(sockets=[listener])
