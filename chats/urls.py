"""
URLs for chats app.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('chats/', views.create_chat, name='create_chat'),
    path('chats/<int:chat_id>/', views.chat_detail, name='chat_detail'),
    path('chats/<int:chat_id>/messages/', views.create_message, name='create_message'),
]
