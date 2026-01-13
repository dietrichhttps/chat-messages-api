"""
Tests for chats app.
"""
import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from .models import Chat, Message


@pytest.fixture
def api_client():
    """Create API client."""
    return APIClient()


@pytest.fixture
def chat():
    """Create a test chat."""
    return Chat.objects.create(title='Test Chat')


@pytest.mark.django_db
class TestChatAPI:
    """Tests for Chat API endpoints."""

    def test_create_chat_success(self, api_client):
        """Test successful chat creation."""
        url = reverse('create_chat')
        data = {'title': 'New Chat'}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert 'id' in response.data
        assert response.data['title'] == 'New Chat'
        assert 'created_at' in response.data
        
        # Verify chat was created in database
        chat = Chat.objects.get(id=response.data['id'])
        assert chat.title == 'New Chat'

    def test_create_chat_empty_title(self, api_client):
        """Test chat creation with empty title."""
        url = reverse('create_chat')
        data = {'title': ''}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_chat_title_too_long(self, api_client):
        """Test chat creation with title too long."""
        url = reverse('create_chat')
        data = {'title': 'a' * 201}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_chat_title_trimmed(self, api_client):
        """Test that title whitespace is trimmed."""
        url = reverse('create_chat')
        data = {'title': '  Trimmed Title  '}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['title'] == 'Trimmed Title'

    def test_get_chat_success(self, api_client, chat):
        """Test successful chat retrieval."""
        url = reverse('chat_detail', kwargs={'chat_id': chat.id})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == chat.id
        assert response.data['title'] == chat.title
        assert 'messages' in response.data
        assert isinstance(response.data['messages'], list)

    def test_get_chat_not_found(self, api_client):
        """Test getting non-existent chat."""
        url = reverse('chat_detail', kwargs={'chat_id': 99999})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_get_chat_with_messages(self, api_client, chat):
        """Test getting chat with messages."""
        # Create messages
        Message.objects.create(chat=chat, text='Message 1')
        Message.objects.create(chat=chat, text='Message 2')
        Message.objects.create(chat=chat, text='Message 3')
        
        url = reverse('chat_detail', kwargs={'chat_id': chat.id})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['messages']) == 3

    def test_get_chat_with_limit(self, api_client, chat):
        """Test getting chat with message limit."""
        # Create 25 messages
        for i in range(25):
            Message.objects.create(chat=chat, text=f'Message {i}')
        
        url = reverse('chat_detail', kwargs={'chat_id': chat.id})
        response = api_client.get(url, {'limit': 10})
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['messages']) == 10

    def test_get_chat_limit_max_100(self, api_client, chat):
        """Test that limit is capped at 100."""
        # Create 150 messages
        for i in range(150):
            Message.objects.create(chat=chat, text=f'Message {i}')
        
        url = reverse('chat_detail', kwargs={'chat_id': chat.id})
        response = api_client.get(url, {'limit': 200})
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['messages']) == 100

    def test_delete_chat_success(self, api_client, chat):
        """Test successful chat deletion."""
        url = reverse('chat_detail', kwargs={'chat_id': chat.id})
        response = api_client.delete(url)
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Chat.objects.filter(id=chat.id).exists()

    def test_delete_chat_cascade_messages(self, api_client, chat):
        """Test that deleting chat deletes all messages."""
        # Create messages
        Message.objects.create(chat=chat, text='Message 1')
        Message.objects.create(chat=chat, text='Message 2')
        
        message_ids = list(Message.objects.filter(chat=chat).values_list('id', flat=True))
        
        url = reverse('chat_detail', kwargs={'chat_id': chat.id})
        response = api_client.delete(url)
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        # Verify messages are deleted
        assert not Message.objects.filter(id__in=message_ids).exists()

    def test_delete_chat_not_found(self, api_client):
        """Test deleting non-existent chat."""
        url = reverse('chat_detail', kwargs={'chat_id': 99999})
        response = api_client.delete(url)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestMessageAPI:
    """Tests for Message API endpoints."""

    def test_create_message_success(self, api_client, chat):
        """Test successful message creation."""
        url = reverse('create_message', kwargs={'chat_id': chat.id})
        data = {'text': 'Hello, world!'}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert 'id' in response.data
        assert response.data['text'] == 'Hello, world!'
        assert response.data['chat_id'] == chat.id
        assert 'created_at' in response.data
        
        # Verify message was created in database
        message = Message.objects.get(id=response.data['id'])
        assert message.text == 'Hello, world!'
        assert message.chat_id == chat.id

    def test_create_message_empty_text(self, api_client, chat):
        """Test message creation with empty text."""
        url = reverse('create_message', kwargs={'chat_id': chat.id})
        data = {'text': ''}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_message_text_too_long(self, api_client, chat):
        """Test message creation with text too long."""
        url = reverse('create_message', kwargs={'chat_id': chat.id})
        data = {'text': 'a' * 5001}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_message_text_trimmed(self, api_client, chat):
        """Test that text whitespace is trimmed."""
        url = reverse('create_message', kwargs={'chat_id': chat.id})
        data = {'text': '  Trimmed Text  '}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['text'] == 'Trimmed Text'

    def test_create_message_chat_not_found(self, api_client):
        """Test creating message in non-existent chat."""
        url = reverse('create_message', kwargs={'chat_id': 99999})
        data = {'text': 'Hello'}
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
