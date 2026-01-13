"""
Models for Chat and Message.
"""
from django.db import models
from django.core.exceptions import ValidationError
import logging

logger = logging.getLogger(__name__)


class Chat(models.Model):
    """Chat model."""
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=200, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        db_table = 'chats'

    def clean(self):
        """Validate title."""
        if not self.title or not self.title.strip():
            raise ValidationError({'title': 'Title cannot be empty'})
        # Trim whitespace
        self.title = self.title.strip()
        if len(self.title) < 1 or len(self.title) > 200:
            raise ValidationError({'title': 'Title must be between 1 and 200 characters'})

    def save(self, *args, **kwargs):
        """Override save to call clean."""
        self.full_clean()
        super().save(*args, **kwargs)
        logger.info(f'Chat created: id={self.id}, title={self.title}')

    def __str__(self):
        return f'Chat {self.id}: {self.title}'


class Message(models.Model):
    """Message model."""
    id = models.AutoField(primary_key=True)
    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        related_name='messages',
        db_index=True
    )
    text = models.TextField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        db_table = 'messages'
        indexes = [
            models.Index(fields=['chat', '-created_at']),
        ]

    def clean(self):
        """Validate text."""
        if not self.text or not self.text.strip():
            raise ValidationError({'text': 'Text cannot be empty'})
        # Trim whitespace
        self.text = self.text.strip()
        if len(self.text) < 1 or len(self.text) > 5000:
            raise ValidationError({'text': 'Text must be between 1 and 5000 characters'})

    def save(self, *args, **kwargs):
        """Override save to call clean."""
        self.full_clean()
        super().save(*args, **kwargs)
        logger.info(f'Message created: id={self.id}, chat_id={self.chat_id}')

    def __str__(self):
        return f'Message {self.id} in Chat {self.chat_id}'
