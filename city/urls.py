from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),                          # list + filters
    path('requests/new/', views.request_new, name='request_new'),
    path('requests/<int:pk>/', views.request_detail, name='request_detail'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
