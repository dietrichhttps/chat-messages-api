"""
Serializers for Chat and Message.
"""
from rest_framework import serializers
from .models import Chat, Message


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model."""
    chat_id = serializers.IntegerField(source='chat.id', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'chat_id', 'text', 'created_at']
        read_only_fields = ['id', 'created_at']


class MessageCreateSerializer(serializers.Serializer):
    """Serializer for creating a message."""
    text = serializers.CharField(
        min_length=1,
        max_length=5000,
        trim_whitespace=True
    )

    def validate_text(self, value):
        """Validate text field."""
        text = value.strip()
        if not text:
            raise serializers.ValidationError("Text cannot be empty")
        if len(text) < 1 or len(text) > 5000:
            raise serializers.ValidationError("Text must be between 1 and 5000 characters")
        return text


class ChatSerializer(serializers.ModelSerializer):
    """Serializer for Chat model with messages."""
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Chat
        fields = ['id', 'title', 'created_at', 'messages']
        read_only_fields = ['id', 'created_at']


class ChatCreateSerializer(serializers.Serializer):
    """Serializer for creating a chat."""
    title = serializers.CharField(
        min_length=1,
        max_length=200,
        trim_whitespace=True
    )

    def validate_title(self, value):
        """Validate title field."""
        title = value.strip()
        if not title:
            raise serializers.ValidationError("Title cannot be empty")
        if len(title) < 1 or len(title) > 200:
            raise serializers.ValidationError("Title must be between 1 and 200 characters")
        return title
