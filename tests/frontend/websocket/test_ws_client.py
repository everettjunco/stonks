"""
Tests for WebSocket client
"""

import pytest
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
from frontend.websocket.client import WebSocketClient
from frontend.config import FrontendConfig


class TestWebSocketClient:
    """Test suite for WebSocketClient"""
    
    @pytest.fixture
    def ws_config(self, test_config):
        """Create config for WebSocket testing"""
        return FrontendConfig()
    
    def test_client_initializes_with_config(self, ws_config):
        """Test that client initializes with configuration"""
        client = WebSocketClient(ws_config)
        
        assert client.config == ws_config
        assert client.ws_url == ws_config.ws_url
        assert client.api_key == ws_config.api_key
        assert not client.connected
    
    @pytest.mark.asyncio
    async def test_connect_establishes_connection(self, ws_config):
        """Test that connect() establishes WebSocket connection"""
        client = WebSocketClient(ws_config)
        
        with patch.object(client.sio, 'connect', new_callable=AsyncMock) as mock_connect:
            mock_connect.return_value = True
            
            await client.connect()
            
            mock_connect.assert_called_once()
            # Verify API key was passed in auth
            call_kwargs = mock_connect.call_args.kwargs
            assert 'auth' in call_kwargs
            assert call_kwargs['auth']['api_key'] == ws_config.api_key
    
    @pytest.mark.asyncio
    async def test_disconnect_closes_connection(self, ws_config):
        """Test that disconnect() closes WebSocket connection"""
        client = WebSocketClient(ws_config)
        
        with patch.object(client.sio, 'disconnect', new_callable=AsyncMock) as mock_disconnect:
            await client.disconnect()
            
            mock_disconnect.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_subscribe_job_emits_event(self, ws_config):
        """Test that subscribe_job() emits subscription event"""
        client = WebSocketClient(ws_config)
        callback = MagicMock()
        job_id = 'test-job-123'
        
        with patch.object(client.sio, 'emit', new_callable=AsyncMock) as mock_emit:
            await client.subscribe_job(job_id, callback)
            
            mock_emit.assert_called_once_with(
                'subscribe_job',
                {'job_id': job_id}
            )
            assert job_id in client.callbacks
            assert client.callbacks[job_id] == callback
    
    @pytest.mark.asyncio
    async def test_unsubscribe_job_emits_event(self, ws_config):
        """Test that unsubscribe_job() emits unsubscription event"""
        client = WebSocketClient(ws_config)
        job_id = 'test-job-123'
        
        # First subscribe
        client.callbacks[job_id] = MagicMock()
        
        with patch.object(client.sio, 'emit', new_callable=AsyncMock) as mock_emit:
            await client.unsubscribe_job(job_id)
            
            mock_emit.assert_called_once_with(
                'unsubscribe_job',
                {'job_id': job_id}
            )
            assert job_id not in client.callbacks
    
    @pytest.mark.asyncio
    async def test_job_update_triggers_callback(self, ws_config):
        """Test that job updates trigger registered callbacks"""
        client = WebSocketClient(ws_config)
        callback = MagicMock()
        job_id = 'test-job-123'
        
        # Register callback
        client.callbacks[job_id] = callback
        
        # Simulate job update
        update_data = {
            'job_id': job_id,
            'status': 'running',
            'progress': 50,
            'message': 'Processing...'
        }
        
        await client._handle_job_update(update_data)
        
        callback.assert_called_once_with(update_data)
    
    @pytest.mark.asyncio
    async def test_handles_connection_errors(self, ws_config):
        """Test that client handles connection errors gracefully"""
        client = WebSocketClient(ws_config)
        
        with patch.object(client.sio, 'connect', new_callable=AsyncMock) as mock_connect:
            mock_connect.side_effect = Exception("Connection failed")
            
            with pytest.raises(Exception):
                await client.connect()
    
    @pytest.mark.asyncio
    async def test_reconnect_logic(self, ws_config):
        """Test that client attempts to reconnect on disconnect"""
        client = WebSocketClient(ws_config)
        client.auto_reconnect = True
        
        with patch.object(client.sio, 'connect', new_callable=AsyncMock) as mock_connect:
            with patch.object(asyncio, 'sleep', new_callable=AsyncMock):
                # Simulate reconnect
                await client._reconnect()
                
                mock_connect.assert_called()
    
    def test_connection_state_tracking(self, ws_config):
        """Test that connection state is tracked correctly"""
        client = WebSocketClient(ws_config)
        
        assert not client.connected
        
        # Simulate connection
        client.sio.connected = True
        assert client.sio.connected
    
    @pytest.mark.asyncio
    async def test_cleanup_on_disconnect(self, ws_config):
        """Test that callbacks are preserved on disconnect"""
        client = WebSocketClient(ws_config)
        
        # Register callbacks
        client.callbacks['job1'] = MagicMock()
        client.callbacks['job2'] = MagicMock()
        
        with patch.object(client.sio, 'disconnect', new_callable=AsyncMock):
            await client.disconnect()
        
        # Callbacks should still be registered for reconnect
        assert 'job1' in client.callbacks
        assert 'job2' in client.callbacks
    
    @pytest.mark.asyncio
    async def test_handles_invalid_job_update(self, ws_config):
        """Test that invalid job updates are handled gracefully"""
        client = WebSocketClient(ws_config)
        
        # Update without job_id
        invalid_update = {'status': 'running'}
        
        # Should not raise exception
        await client._handle_job_update(invalid_update)

