from django.urls import path
from . import views

urlpatterns = [
    path('parking-log/', views.ParkingLogCreateView.as_view(), name='parking-log-create'),
    path('parking-logs/', views.ParkingLogListView.as_view(), name='parking-log-list'),
]
