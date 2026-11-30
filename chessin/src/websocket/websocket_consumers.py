# chessin/src/websocket_consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ChessConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        
        # Sirf authenticated users ko allow karo
        if not self.user.is_authenticated:
            await self.close()
            return
        
        # Har user ka apna group (private messages ke liye)
        self.group_name = f"user_{self.user.id}"
        
        # Group mein add karo
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        
        await self.accept()
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': f'Welcome {self.user.username}!',
        }))

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data.get('message', '')
        
        # Example: echo back (aap apni logic daal sakte ho)
        await self.send(text_data=json.dumps({
            'type': 'message_received',
            'message': message,
            'sender': self.user.username,
        }))