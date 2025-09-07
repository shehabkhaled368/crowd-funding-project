from django.urls import path
from . import views

app_name = 'home'  

urlpatterns = [
    path('', views.homepage, name='homepage'), 
    path('search/', views.search, name='search'),
    path('project/<int:pk>/', views.project_detail, name='project_detail'),
]
