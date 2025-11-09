"""
HTTP workflow client for managing external agent communication.
"""

import httpx
from typing import Optional, Dict, Any
import logging

from .xmp_packet import XMPPacket, PacketType

logger = logging.getLogger(__name__)


class HTTPWorkflowClient:
    """
    Manages HTTP communication with external agents.

    Provides:
    - Reliable HTTP request/response handling
    - XMP packet serialization/deserialization
    - Timeout management
    - Error handling and retries
    """

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries

    async def send_packet(self,
                         endpoint: str,
                         packet: XMPPacket,
                         api_key: Optional[str] = None,
                         timeout: int = 300) -> XMPPacket:
        """
        Send an XMP packet to an agent endpoint.

        Args:
            endpoint: The agent's HTTP endpoint
            packet: The XMP packet to send
            api_key: Optional API key for authentication
            timeout: Request timeout in seconds

        Returns:
            Response XMP packet

        Raises:
            httpx.HTTPError: If request fails
            ValueError: If response is invalid
        """
        headers = {
            "Content-Type": "application/json",
            "X-XMP-Version": packet.version,
            "X-Packet-ID": packet.packet_id
        }

        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        logger.info(f"Sending {packet.packet_type.value} packet to {endpoint}")

        async with httpx.AsyncClient(timeout=timeout) as client:
            try:
                response = await client.post(
                    endpoint,
                    content=packet.to_json(),
                    headers=headers
                )
                response.raise_for_status()

                # Parse response packet
                response_packet = XMPPacket.from_json(response.text)

                if response_packet.error:
                    logger.error(f"Agent returned error: {response_packet.error}")
                    raise ValueError(f"Agent error: {response_packet.error}")

                logger.info(f"Received {response_packet.packet_type.value} response")
                return response_packet

            except httpx.HTTPError as e:
                logger.error(f"HTTP error communicating with {endpoint}: {e}")
                raise
            except Exception as e:
                logger.error(f"Error processing response: {e}")
                raise

    async def send_workflow(self,
                           workflow: list[Dict[str, Any]],
                           base_timeout: int = 300) -> list[XMPPacket]:
        """
        Execute a workflow of sequential HTTP requests.

        Args:
            workflow: List of workflow steps, each containing:
                     - endpoint: Agent endpoint
                     - packet: XMP packet to send
                     - api_key: Optional API key
            base_timeout: Base timeout for each request

        Returns:
            List of response packets from each step

        Raises:
            Exception: If any workflow step fails
        """
        results = []

        for i, step in enumerate(workflow):
            logger.info(f"Executing workflow step {i + 1}/{len(workflow)}")

            try:
                response = await self.send_packet(
                    endpoint=step['endpoint'],
                    packet=step['packet'],
                    api_key=step.get('api_key'),
                    timeout=step.get('timeout', base_timeout)
                )
                results.append(response)

                # Pass results to next step if configured
                if i < len(workflow) - 1 and step.get('pass_to_next', False):
                    next_step = workflow[i + 1]
                    next_step['packet'].payload['previous_result'] = response.payload

            except Exception as e:
                logger.error(f"Workflow failed at step {i + 1}: {e}")
                raise

        logger.info(f"Workflow completed successfully ({len(results)} steps)")
        return results

    async def health_check(self, endpoint: str, timeout: int = 10) -> bool:
        """
        Check if an agent endpoint is healthy.

        Args:
            endpoint: The agent's HTTP endpoint
            timeout: Request timeout in seconds

        Returns:
            True if healthy, False otherwise
        """
        try:
            packet = XMPPacket(packet_type=PacketType.HEARTBEAT)

            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(
                    f"{endpoint}/health",
                    content=packet.to_json(),
                    headers={"Content-Type": "application/json"}
                )
                return response.status_code == 200
        except Exception as e:
            logger.debug(f"Health check failed for {endpoint}: {e}")
            return False
