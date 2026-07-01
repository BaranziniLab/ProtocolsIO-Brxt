"""Command-line entry point for ProtocolsIOAgent."""

import logging
import os

from protocolsioagent.server import main as server_main

logger = logging.getLogger("ProtocolsIOAgent")


def main() -> None:
    log_level = os.getenv("PROTOCOLS_IO_LOG_LEVEL", "INFO")
    logging.basicConfig(level=getattr(logging, log_level.upper(), logging.INFO))
    logger.info("Starting ProtocolsIOAgent")
    server_main(log_level=log_level)


if __name__ == "__main__":
    main()
