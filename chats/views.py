"""
Views for Chat and Message API.
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import transaction
import logging

from .models import Chat, Message
from .serializers import (
    ChatSerializer,
    ChatCreateSerializer,
    MessageSerializer,
    MessageCreateSerializer
)

logger = logging.getLogger(__name__)


@api_view(['POST'])
def create_chat(request):
    """
    Create a new chat.
    
    POST /chats/
    Body: {"title": "string"}
    """
    serializer = ChatCreateSerializer(data=request.data)
    if not serializer.is_valid():
        logger.warning(f'Invalid chat creation request: {serializer.errors}')
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    title = serializer.validated_data['title']
    chat = Chat.objects.create(title=title)
    
    response_serializer = ChatSerializer(chat)
    logger.info(f'Chat created successfully: id={chat.id}')
    return Response(response_serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def create_message(request, chat_id):
    """
    Create a new message in a chat.
    
    POST /chats/{id}/messages/
    Body: {"text": "string"}
    """
    chat = get_object_or_404(Chat, id=chat_id)
    
    serializer = MessageCreateSerializer(data=request.data)
    if not serializer.is_valid():
        logger.warning(f'Invalid message creation request for chat {chat_id}: {serializer.errors}')
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    text = serializer.validated_data['text']
    message = Message.objects.create(chat=chat, text=text)
    
    response_serializer = MessageSerializer(message)
    logger.info(f'Message created successfully: id={message.id}, chat_id={chat_id}')
    return Response(response_serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'DELETE'])
def chat_detail(request, chat_id):
    """
    Get or delete a chat.
    
    GET /chats/{id}?limit=20
    Query params: limit (default 20, max 100)
    
    DELETE /chats/{id}
    """
    chat = get_object_or_404(Chat, id=chat_id)
    
    if request.method == 'GET':
        # Get limit from query params
        limit = request.query_params.get('limit', '20')
        try:
            limit = int(limit)
            if limit < 1:
                limit = 20
            elif limit > 100:
                limit = 100
        except (ValueError, TypeError):
            limit = 20
        
        # Get latest messages (most recent first, then reverse to show in chronological order)
        messages = list(chat.messages.all()[:limit])
        messages.reverse()  # Show oldest messages first (chronological order)
        
        serializer = ChatSerializer(chat)
        # Override messages in serializer data
        serializer_data = serializer.data
        serializer_data['messages'] = MessageSerializer(messages, many=True).data
        
        logger.info(f'Chat {chat_id} retrieved with {len(messages)} messages')
        return Response(serializer_data)
    
    elif request.method == 'DELETE':
        with transaction.atomic():
            # Messages will be deleted automatically due to CASCADE
            chat.delete()
        
        logger.info(f'Chat {chat_id} deleted successfully')
        return Response(status=status.HTTP_204_NO_CONTENT)
