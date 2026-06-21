from django.urls import path
from . import views

urlpatterns = [
    path('', views.explainer_view, name='explainer'),
    path('prompt-generator/', views.prompt_generator_view, name='prompt_generator'),
    path('set-api-key/', views.set_api_key, name='set_api_key'),
    path('api/explain/', views.api_explain, name='api_explain'),
    path('api/chat/', views.api_chat, name='api_chat'),
]
