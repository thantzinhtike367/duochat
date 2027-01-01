import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import PrivateRoom, Message

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'duo_{self.room_name}'
        self.user = self.scope['user']

        if not self.user.is_authenticated or not await self.check_room_access():
            await self.close()
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get('type')

        if msg_type == 'chat_message':
            message_text = data.get('text', '').strip()
            if message_text:
                saved = await self.save_text_message(message_text)
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'broadcast_message',
                        'payload': {
                            'type': 'chat_message',
                            'id': saved.id,
                            'sender': self.user.username,
                            'text': saved.text,
                            'time': saved.timestamp.strftime('%I:%M %p'),
                        }
                    }
                )

        elif msg_type == 'edit_message':
            msg_id = data.get('id')
            new_text = data.get('text', '').strip()
            if msg_id and new_text:
                updated = await self.edit_text_message(msg_id, new_text)
                if updated:
                    await self.channel_layer.group_send(
                        self.room_group_name,
                        {
                            'type': 'broadcast_message',
                            'payload': {
                                'type': 'edit_message',
                                'id': msg_id,
                                'text': new_text,
                            }
                        }
                    )

        elif msg_type == 'delete_message':
            msg_id = data.get('id')
            if msg_id:
                deleted = await self.delete_text_message(msg_id)
                if deleted:
                    await self.channel_layer.group_send(
                        self.room_group_name,
                        {
                            'type': 'broadcast_message',
                            'payload': {
                                'type': 'delete_message',
                                'id': msg_id,
                            }
                        }
                    )

        elif msg_type == 'voice_note':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'broadcast_message',
                    'payload': {
                        'type': 'voice_note',
                        'id': data.get('id'),
                        'sender': self.user.username,
                        'audio_url': data.get('audio_url'),
                        'duration': data.get('duration', '0:01'),
                        'time': data.get('time'),
                    }
                }
            )

        elif msg_type in ('webrtc_offer', 'webrtc_answer', 'ice_candidate', 'end_call', 'typing', 'seen'):
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'broadcast_signal',
                    'sender_channel': self.channel_name,
                    'payload': {
                        **data,
                        'sender': self.user.username,
                    }
                }
            )

    async def broadcast_message(self, event):
        await self.send(text_data=json.dumps(event['payload']))

    async def broadcast_signal(self, event):
        if self.channel_name != event['sender_channel']:
            await self.send(text_data=json.dumps(event['payload']))

    @database_sync_to_async
    def check_room_access(self):
        try:
            room = PrivateRoom.objects.get(name=self.room_name)
            return room.has_access(self.user)
        except PrivateRoom.DoesNotExist:
            return False

    @database_sync_to_async
    def save_text_message(self, text):
        room = PrivateRoom.objects.get(name=self.room_name)
        return Message.objects.create(room=room, sender=self.user, text=text)

    @database_sync_to_async
    def edit_text_message(self, msg_id, new_text):
        try:
            msg = Message.objects.get(id=msg_id, sender=self.user)
            msg.text = new_text
            msg.save()
            return True
        except Message.DoesNotExist:
            return False

    @database_sync_to_async
    def delete_text_message(self, msg_id):
        try:
            msg = Message.objects.get(id=msg_id, sender=self.user)
            msg.delete()
            return True
        except Message.DoesNotExist:
            return False
