"""
WebSocket client for real-time job updates
"""

import logging
import asyncio
from typing import Dict, Callable, Optional
import socketio

from frontend.config import FrontendConfig

logger = logging.getLogger(__name__)


class WebSocketClient:
    """
    WebSocket client for subscribing to real-time job updates.
    
    Features:
        - Automatic authentication with API key
        - Job-specific subscriptions
        - Callback-based update handling
        - Auto-reconnect on disconnect
    """
    
    def __init__(self, config: FrontendConfig, auto_reconnect: bool = True):
        """
        Initialize WebSocket client.
        
        Args:
            config: Frontend configuration
            auto_reconnect: Enable automatic reconnection
        """
        self.config = config
        self.ws_url = config.ws_url
        self.api_key = config.api_key
        self.auto_reconnect = auto_reconnect
        
        # Socket.IO client
        self.sio = socketio.AsyncClient(
            logger=logger,
            engineio_logger=logger
        )
        
        # Callback registry: {job_id: callback_function}
        self.callbacks: Dict[str, Callable] = {}
        
        # Connection state
        self._reconnect_task = None
        self._reconnect_delay = 5  # seconds
        
        # Register event handlers
        self._register_handlers()
    
    def _register_handlers(self):
        """Register Socket.IO event handlers"""
        
        @self.sio.event
        async def connect():
            """Handle successful connection"""
            logger.info("WebSocket connected to server")
            
            # Resubscribe to jobs if reconnecting
            for job_id in list(self.callbacks.keys()):
                await self.sio.emit('subscribe_job', {'job_id': job_id})
                logger.info(f"Resubscribed to job {job_id}")
        
        @self.sio.event
        async def disconnect():
            """Handle disconnection"""
            logger.warning("WebSocket disconnected from server")
            
            # Attempt reconnect if enabled
            if self.auto_reconnect and not self._reconnect_task:
                self._reconnect_task = asyncio.create_task(self._reconnect())
        
        @self.sio.event
        async def connect_error(data):
            """Handle connection errors"""
            logger.error(f"WebSocket connection error: {data}")
        
        @self.sio.event
        async def job_update(data):
            """Handle job update events"""
            await self._handle_job_update(data)
        
        @self.sio.event
        async def subscribed(data):
            """Handle subscription confirmation"""
            job_id = data.get('job_id')
            logger.info(f"Subscription confirmed for job {job_id}")
        
        @self.sio.event
        async def unsubscribed(data):
            """Handle unsubscription confirmation"""
            job_id = data.get('job_id')
            logger.info(f"Unsubscription confirmed for job {job_id}")
        
        @self.sio.event
        async def error(data):
            """Handle server errors"""
            logger.error(f"WebSocket server error: {data}")
    
    async def connect(self):
        """
        Establish WebSocket connection.
        
        Raises:
            Exception: If connection fails
        """
        try:
            # Connect with API key authentication
            await self.sio.connect(
                self.ws_url,
                auth={'api_key': self.api_key},
                transports=['websocket'],
                wait_timeout=10
            )
            
            logger.info(f"Connected to WebSocket server at {self.ws_url}")
        
        except Exception as e:
            logger.error(f"Failed to connect to WebSocket: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from WebSocket server"""
        # Cancel reconnect task if running
        if self._reconnect_task:
            self._reconnect_task.cancel()
            try:
                await self._reconnect_task
            except asyncio.CancelledError:
                pass
            self._reconnect_task = None
        
        # Disconnect
        if self.sio.connected:
            await self.sio.disconnect()
            logger.info("Disconnected from WebSocket server")
    
    async def subscribe_job(self, job_id: str, callback: Callable):
        """
        Subscribe to job updates.
        
        Args:
            job_id: Job identifier
            callback: Function to call on job updates
        """
        # Register callback
        self.callbacks[job_id] = callback
        
        # Send subscription request
        if self.sio.connected:
            await self.sio.emit('subscribe_job', {'job_id': job_id})
            logger.info(f"Subscribed to job {job_id}")
        else:
            logger.warning(f"Not connected - will subscribe to {job_id} on connect")
    
    async def unsubscribe_job(self, job_id: str):
        """
        Unsubscribe from job updates.
        
        Args:
            job_id: Job identifier
        """
        # Remove callback
        if job_id in self.callbacks:
            del self.callbacks[job_id]
        
        # Send unsubscription request
        if self.sio.connected:
            await self.sio.emit('unsubscribe_job', {'job_id': job_id})
            logger.info(f"Unsubscribed from job {job_id}")
    
    async def _handle_job_update(self, data: dict):
        """
        Handle job update from server.
        
        Args:
            data: Update data
        """
        job_id = data.get('job_id')
        
        if not job_id:
            logger.warning("Received job update without job_id")
            return
        
        # Call registered callback
        if job_id in self.callbacks:
            try:
                callback = self.callbacks[job_id]
                
                # Call callback (support both sync and async)
                if asyncio.iscoroutinefunction(callback):
                    await callback(data)
                else:
                    callback(data)
                
                logger.debug(f"Processed update for job {job_id}")
            
            except Exception as e:
                logger.error(f"Error in callback for job {job_id}: {e}", exc_info=True)
        else:
            logger.debug(f"Received update for unsubscribed job {job_id}")
    
    async def _reconnect(self):
        """Attempt to reconnect after disconnect"""
        logger.info("Starting reconnect attempts...")
        
        while self.auto_reconnect and not self.sio.connected:
            try:
                logger.info(f"Attempting to reconnect (delay: {self._reconnect_delay}s)")
                await asyncio.sleep(self._reconnect_delay)
                
                await self.connect()
                
                logger.info("Reconnection successful")
                break
            
            except Exception as e:
                logger.warning(f"Reconnect attempt failed: {e}")
                # Exponential backoff (max 60s)
                self._reconnect_delay = min(self._reconnect_delay * 2, 60)
        
        # Reset reconnect task
        self._reconnect_task = None
        # Reset delay for next disconnect
        self._reconnect_delay = 5
    
    @property
    def connected(self) -> bool:
        """Check if WebSocket is connected"""
        return self.sio.connected
    
    async def wait(self):
        """Wait for WebSocket connection to close"""
        await self.sio.wait()
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.disconnect()

