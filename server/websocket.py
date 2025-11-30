"""
WebSocket server for real-time job updates
"""

import os
import logging
import json
import asyncio
from typing import Dict, Set
import socketio
import aioredis
from fastapi import FastAPI

logger = logging.getLogger(__name__)


class JobWebSocketManager:
    """
    Manages WebSocket connections for real-time job updates.
    
    Features:
        - Client authentication via API key
        - Job-specific subscriptions
        - Redis pub/sub for job updates
        - Automatic cleanup on disconnect
    """
    
    def __init__(self, redis_url: str = None, api_key: str = None):
        """
        Initialize WebSocket manager.
        
        Args:
            redis_url: Redis connection URL
            api_key: API key for authentication
        """
        self.redis_url = redis_url or os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
        self.api_key = api_key or os.getenv("API_KEY", "stonks-api-key-change-in-production")
        
        # Create Socket.IO server
        self.sio = socketio.AsyncServer(
            async_mode='asgi',
            cors_allowed_origins='*',  # Configure appropriately for production
            logger=logger,
            engineio_logger=logger
        )
        
        # Track subscriptions: {sid: set(job_ids)}
        self.subscriptions: Dict[str, Set[str]] = {}
        
        # Redis client for pub/sub
        self.redis = None
        self.pubsub_task = None
        
        # Register event handlers
        self._register_handlers()
    
    def _register_handlers(self):
        """Register Socket.IO event handlers"""
        
        @self.sio.event
        async def connect(sid, environ, auth):
            """Handle client connection with authentication"""
            # Authenticate using API key
            if not auth or auth.get('api_key') != self.api_key:
                logger.warning(f"WebSocket connection rejected: invalid API key from {sid}")
                return False
            
            logger.info(f"WebSocket client connected: {sid}")
            self.subscriptions[sid] = set()
            return True
        
        @self.sio.event
        async def disconnect(sid):
            """Handle client disconnect and cleanup"""
            logger.info(f"WebSocket client disconnected: {sid}")
            
            # Cleanup subscriptions
            if sid in self.subscriptions:
                del self.subscriptions[sid]
        
        @self.sio.event
        async def subscribe_job(sid, data):
            """Subscribe client to job updates"""
            job_id = data.get('job_id')
            
            if not job_id:
                await self.sio.emit('error', {'message': 'job_id required'}, room=sid)
                return
            
            if sid not in self.subscriptions:
                self.subscriptions[sid] = set()
            
            self.subscriptions[sid].add(job_id)
            logger.info(f"Client {sid} subscribed to job {job_id}")
            
            await self.sio.emit(
                'subscribed',
                {'job_id': job_id, 'message': f'Subscribed to job {job_id}'},
                room=sid
            )
        
        @self.sio.event
        async def unsubscribe_job(sid, data):
            """Unsubscribe client from job updates"""
            job_id = data.get('job_id')
            
            if not job_id:
                await self.sio.emit('error', {'message': 'job_id required'}, room=sid)
                return
            
            if sid in self.subscriptions and job_id in self.subscriptions[sid]:
                self.subscriptions[sid].remove(job_id)
                logger.info(f"Client {sid} unsubscribed from job {job_id}")
                
                await self.sio.emit(
                    'unsubscribed',
                    {'job_id': job_id, 'message': f'Unsubscribed from job {job_id}'},
                    room=sid
                )
    
    async def start(self):
        """Start Redis pub/sub listener"""
        logger.info(f"Starting WebSocket manager with Redis URL: {self.redis_url}")
        
        # Connect to Redis
        self.redis = await aioredis.from_url(
            self.redis_url,
            decode_responses=True
        )
        
        # Start pub/sub listener task
        self.pubsub_task = asyncio.create_task(self._listen_redis_updates())
    
    async def stop(self):
        """Stop pub/sub listener and cleanup"""
        logger.info("Stopping WebSocket manager")
        
        if self.pubsub_task:
            self.pubsub_task.cancel()
            try:
                await self.pubsub_task
            except asyncio.CancelledError:
                pass
        
        if self.redis:
            await self.redis.close()
    
    async def _listen_redis_updates(self):
        """Listen for job updates from Redis pub/sub"""
        logger.info("Starting Redis pub/sub listener")
        
        pubsub = self.redis.pubsub()
        
        # Subscribe to all job update channels (pattern matching)
        await pubsub.psubscribe('job_updates:*')
        
        try:
            async for message in pubsub.listen():
                if message['type'] == 'pmessage':
                    await self._handle_job_update(message)
        except asyncio.CancelledError:
            logger.info("Redis pub/sub listener cancelled")
            await pubsub.punsubscribe('job_updates:*')
            await pubsub.close()
            raise
        except Exception as e:
            logger.error(f"Error in Redis pub/sub listener: {e}", exc_info=True)
    
    async def _handle_job_update(self, message):
        """Handle job update message from Redis"""
        try:
            # Parse channel to get job_id
            channel = message['channel']
            job_id = channel.split(':', 1)[1] if ':' in channel else None
            
            if not job_id:
                logger.warning(f"Invalid channel format: {channel}")
                return
            
            # Parse update data
            update_data = json.loads(message['data'])
            
            # Broadcast to subscribed clients
            for sid, subscribed_jobs in self.subscriptions.items():
                if job_id in subscribed_jobs:
                    await self.sio.emit('job_update', update_data, room=sid)
                    logger.debug(f"Sent job update for {job_id} to client {sid}")
        
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse job update JSON: {e}")
        except Exception as e:
            logger.error(f"Error handling job update: {e}", exc_info=True)
    
    async def publish_job_update(self, job_id: str, update_data: dict):
        """
        Publish job update to Redis (for testing or direct use).
        
        Args:
            job_id: Job identifier
            update_data: Update data to publish
        """
        if not self.redis:
            raise RuntimeError("WebSocket manager not started")
        
        channel = f"job_updates:{job_id}"
        await self.redis.publish(channel, json.dumps(update_data))
        logger.debug(f"Published update for job {job_id} to {channel}")
    
    def get_asgi_app(self):
        """Get ASGI app for mounting in FastAPI"""
        return socketio.ASGIApp(self.sio)


# Global instance
ws_manager = None


def get_websocket_manager() -> JobWebSocketManager:
    """Get global WebSocket manager instance"""
    global ws_manager
    if ws_manager is None:
        ws_manager = JobWebSocketManager()
    return ws_manager


async def init_websocket(app: FastAPI):
    """
    Initialize WebSocket manager on app startup.
    
    Args:
        app: FastAPI application
    """
    manager = get_websocket_manager()
    await manager.start()
    
    # Store in app state for access in other modules
    app.state.ws_manager = manager
    
    logger.info("WebSocket manager initialized")


async def shutdown_websocket(app: FastAPI):
    """
    Shutdown WebSocket manager on app shutdown.
    
    Args:
        app: FastAPI application
    """
    if hasattr(app.state, 'ws_manager'):
        await app.state.ws_manager.stop()
        logger.info("WebSocket manager shutdown complete")

