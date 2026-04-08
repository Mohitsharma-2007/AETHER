# core/launch.py
"""Unified launcher — starts FastAPI + gRPC in a single asyncio event loop.

Usage:
    python -m core.launch              # both servers
    python -m core.launch --grpc-only  # gRPC on :50051 only
    python -m core.launch --http-only  # FastAPI on :8000  only
"""

import asyncio
import argparse
import signal
import sys
from pathlib import Path

import structlog
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).parent.parent / ".env")

logger = structlog.get_logger()


# ──────────── FastAPI runner ────────────

async def start_fastapi(host: str = "0.0.0.0", port: int = 8000):
    """Run the FastAPI/uvicorn server inside the shared event loop."""
    import uvicorn
    from core.api.server import app

    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        log_level="info",
        # Let uvicorn reuse the running loop instead of creating its own
        loop="none",
    )
    server = uvicorn.Server(config)

    logger.info("fastapi.server.starting", host=host, port=port)
    await server.serve()


# ──────────── gRPC runner ────────────

async def start_grpc(port: int = 50051):
    """Start the async gRPC server and wait for termination."""
    from core.grpc_server import serve

    server = await serve(port=port)
    logger.info("grpc.server.ready", port=port)
    await server.wait_for_termination()


# ──────────── Unified launcher ────────────

async def launch(
    http_host: str = "0.0.0.0",
    http_port: int = 8000,
    grpc_port: int = 50051,
    grpc_only: bool = False,
    http_only: bool = False,
):
    """Start both servers concurrently using asyncio.gather().

    Either server crashing will cancel the other via gather's default
    behaviour (first exception propagates).
    """
    loop = asyncio.get_running_loop()

    # Graceful shutdown on SIGINT / SIGTERM (Unix) or Ctrl-C (Windows)
    shutdown_event = asyncio.Event()

    def _signal_handler():
        logger.info("launch.shutdown_signal")
        shutdown_event.set()

    # Windows does not support add_signal_handler, fall back to signal.signal
    if sys.platform == "win32":
        signal.signal(signal.SIGINT, lambda *_: _signal_handler())
        signal.signal(signal.SIGTERM, lambda *_: _signal_handler())
    else:
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, _signal_handler)

    tasks = []

    if not grpc_only:
        tasks.append(asyncio.create_task(
            start_fastapi(host=http_host, port=http_port),
            name="fastapi",
        ))

    if not http_only:
        tasks.append(asyncio.create_task(
            start_grpc(port=grpc_port),
            name="grpc",
        ))

    if not tasks:
        logger.error("launch.no_servers", msg="Both --grpc-only and --http-only cannot be set together")
        return

    logger.info(
        "launch.starting",
        servers=[t.get_name() for t in tasks],
        http_port=http_port if not grpc_only else None,
        grpc_port=grpc_port if not http_only else None,
    )

    # Wait for shutdown signal or server crash
    done, pending = await asyncio.wait(
        [*tasks, asyncio.create_task(shutdown_event.wait(), name="shutdown")],
        return_when=asyncio.FIRST_COMPLETED,
    )

    # Cancel remaining tasks
    for task in pending:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    logger.info("launch.stopped")


def main():
    parser = argparse.ArgumentParser(description="AETHER unified server launcher")
    parser.add_argument("--http-host", default="0.0.0.0", help="FastAPI bind host (default: 0.0.0.0)")
    parser.add_argument("--http-port", type=int, default=8000, help="FastAPI port (default: 8000)")
    parser.add_argument("--grpc-port", type=int, default=50051, help="gRPC port (default: 50051)")
    parser.add_argument("--grpc-only", action="store_true", help="Start only the gRPC server")
    parser.add_argument("--http-only", action="store_true", help="Start only the FastAPI server")
    args = parser.parse_args()

    print(r"""
     █████╗ ███████╗████████╗██╗  ██╗███████╗██████╗
    ██╔══██╗██╔════╝╚══██╔══╝██║  ██║██╔════╝██╔══██╗
    ███████║█████╗     ██║   ███████║█████╗  ██████╔╝
    ██╔══██║██╔══╝     ██║   ██╔══██║██╔══╝  ██╔══██╗
    ██║  ██║███████╗   ██║   ██║  ██║███████╗██║  ██║
    ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
    AI Agent OS for Robotics — Unified Launcher
    """)

    asyncio.run(
        launch(
            http_host=args.http_host,
            http_port=args.http_port,
            grpc_port=args.grpc_port,
            grpc_only=args.grpc_only,
            http_only=args.http_only,
        )
    )


if __name__ == "__main__":
    main()
