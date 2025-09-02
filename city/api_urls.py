from django.urls import path
from . import api

urlpatterns = [
    path('requests/', api.requests_list, name='api_requests_list'),
    path('requests/summary/', api.requests_summary, name='api_requests_summary'),  # NEW
    path('requests/<int:pk>/', api.request_detail, name='api_request_detail'),
    path('requests/create/', api.request_create, name='api_request_create'),
    path('requests/<int:pk>/updates/', api.request_add_update, name='api_request_add_update'),
    path('requests/<int:pk>/assign/', api.request_assign, name='api_request_assign'),
]
