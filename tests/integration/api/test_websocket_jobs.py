"""
Integration tests for WebSocket job tracking
"""

import pytest
import asyncio
import json
from socketio import AsyncClient
from fastapi.testclient import TestClient


class TestWebSocketJobTracking:
    """Test suite for WebSocket job tracking functionality"""
    
    @pytest.mark.asyncio
    async def test_websocket_connection_established(self, test_client, api_key):
        """Test that WebSocket connection can be established"""
        sio = AsyncClient()
        
        # Connect with API key authentication
        connected = await sio.connect(
            f"http://testserver",
            auth={"api_key": api_key},
            transports=['websocket']
        )
        
        assert sio.connected
        await sio.disconnect()
    
    @pytest.mark.asyncio
    async def test_websocket_authentication_required(self, test_client):
        """Test that WebSocket requires API key authentication"""
        sio = AsyncClient()
        
        with pytest.raises(Exception):
            # Should fail without API key
            await sio.connect(
                f"http://testserver",
                transports=['websocket']
            )
    
    @pytest.mark.asyncio
    async def test_subscribe_to_job_updates(self, test_client, api_key):
        """Test subscribing to job updates"""
        sio = AsyncClient()
        received_updates = []
        
        @sio.on('job_update')
        def on_job_update(data):
            received_updates.append(data)
        
        await sio.connect(
            f"http://testserver",
            auth={"api_key": api_key},
            transports=['websocket']
        )
        
        # Subscribe to specific job
        await sio.emit('subscribe_job', {'job_id': 'test-job-123'})
        
        # Wait for subscription confirmation
        await asyncio.sleep(0.1)
        
        assert sio.connected
        await sio.disconnect()
    
    @pytest.mark.asyncio
    async def test_client_receives_job_status_updates(self, test_client, api_key, redis_client):
        """Test that client receives job status updates via WebSocket"""
        sio = AsyncClient()
        received_updates = []
        update_event = asyncio.Event()
        
        @sio.on('job_update')
        def on_job_update(data):
            received_updates.append(data)
            update_event.set()
        
        await sio.connect(
            f"http://testserver",
            auth={"api_key": api_key},
            transports=['websocket']
        )
        
        job_id = 'test-job-456'
        await sio.emit('subscribe_job', {'job_id': job_id})
        await asyncio.sleep(0.1)
        
        # Simulate backend publishing job update to Redis
        update_data = {
            'job_id': job_id,
            'status': 'running',
            'progress': 45,
            'stage': 'feature_engineering',
            'message': 'Calculating technical indicators...'
        }
        
        await redis_client.publish(
            f'job_updates:{job_id}',
            json.dumps(update_data)
        )
        
        # Wait for update to be received
        await asyncio.wait_for(update_event.wait(), timeout=2.0)
        
        assert len(received_updates) > 0
        assert received_updates[0]['job_id'] == job_id
        assert received_updates[0]['status'] == 'running'
        assert received_updates[0]['progress'] == 45
        
        await sio.disconnect()
    
    @pytest.mark.asyncio
    async def test_multiple_clients_different_jobs(self, test_client, api_key, redis_client):
        """Test multiple clients can subscribe to different jobs"""
        sio1 = AsyncClient()
        sio2 = AsyncClient()
        updates1 = []
        updates2 = []
        
        @sio1.on('job_update')
        def on_update1(data):
            updates1.append(data)
        
        @sio2.on('job_update')
        def on_update2(data):
            updates2.append(data)
        
        # Connect both clients
        await sio1.connect(
            f"http://testserver",
            auth={"api_key": api_key},
            transports=['websocket']
        )
        await sio2.connect(
            f"http://testserver",
            auth={"api_key": api_key},
            transports=['websocket']
        )
        
        # Subscribe to different jobs
        job_id1 = 'job-1'
        job_id2 = 'job-2'
        
        await sio1.emit('subscribe_job', {'job_id': job_id1})
        await sio2.emit('subscribe_job', {'job_id': job_id2})
        await asyncio.sleep(0.1)
        
        # Publish update for job 1
        await redis_client.publish(
            f'job_updates:{job_id1}',
            json.dumps({'job_id': job_id1, 'status': 'running'})
        )
        
        await asyncio.sleep(0.2)
        
        # Only client 1 should receive update
        assert len(updates1) > 0
        assert len(updates2) == 0
        
        await sio1.disconnect()
        await sio2.disconnect()
    
    @pytest.mark.asyncio
    async def test_unsubscribe_from_job(self, test_client, api_key, redis_client):
        """Test unsubscribing from job updates"""
        sio = AsyncClient()
        received_updates = []
        
        @sio.on('job_update')
        def on_job_update(data):
            received_updates.append(data)
        
        await sio.connect(
            f"http://testserver",
            auth={"api_key": api_key},
            transports=['websocket']
        )
        
        job_id = 'test-job-789'
        
        # Subscribe
        await sio.emit('subscribe_job', {'job_id': job_id})
        await asyncio.sleep(0.1)
        
        # Unsubscribe
        await sio.emit('unsubscribe_job', {'job_id': job_id})
        await asyncio.sleep(0.1)
        
        # Publish update - should not be received
        await redis_client.publish(
            f'job_updates:{job_id}',
            json.dumps({'job_id': job_id, 'status': 'running'})
        )
        
        await asyncio.sleep(0.2)
        
        assert len(received_updates) == 0
        
        await sio.disconnect()
    
    @pytest.mark.asyncio
    async def test_connection_cleanup_on_disconnect(self, test_client, api_key):
        """Test that connection is properly cleaned up on disconnect"""
        sio = AsyncClient()
        
        await sio.connect(
            f"http://testserver",
            auth={"api_key": api_key},
            transports=['websocket']
        )
        
        job_id = 'test-job-cleanup'
        await sio.emit('subscribe_job', {'job_id': job_id})
        await asyncio.sleep(0.1)
        
        # Disconnect
        await sio.disconnect()
        
        # Verify disconnected
        assert not sio.connected
    
    @pytest.mark.asyncio
    async def test_invalid_api_key_rejected(self, test_client):
        """Test that invalid API key is rejected"""
        sio = AsyncClient()
        
        with pytest.raises(Exception):
            await sio.connect(
                f"http://testserver",
                auth={"api_key": "invalid-key"},
                transports=['websocket']
            )

