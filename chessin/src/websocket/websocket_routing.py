# chessin/src/websocket_routing.py
from django.urls import path
from chessin.src.websocket.websocket_consumers import ChessConsumer

websocket_urlpatterns = [
    path('ws/chess/', ChessConsumer.as_asgi()),
]