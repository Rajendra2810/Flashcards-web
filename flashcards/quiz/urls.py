from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home / Card List
    path('', views.question_list, name='question_list'),
    path('add/', views.question_add, name='question_add'),
    path('edit/<int:pk>/', views.question_edit, name='question_edit'),
    path('practice/<int:pk>/', views.practice, name='practice'),
    path('check/<int:pk>/', views.check_answer, name='check_answer'),
    path('delete/<int:pk>/', views.question_delete, name='question_delete'),

    # Flashcard Sets / Categories
    path('sets/', views.flashcard_set_list, name='flashcard_set_list'),
    path('sets/create/', views.flashcard_set_create, name='flashcard_set_create'),
    path('sets/<int:pk>/', views.flashcard_set_detail, name='flashcard_set_detail'),
    path('sets/<int:pk>/delete/', views.flashcard_set_delete, name='flashcard_set_delete'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Quiz Mode
    path('quiz/', views.quiz_mode, name='quiz_mode'),
    path('quiz/answer/<int:pk>/', views.quiz_answer, name='quiz_answer'),
    path('quiz/reset/', views.quiz_reset, name='quiz_reset'),

    # Favorites
    path('favorite/<int:pk>/', views.toggle_favorite, name='toggle_favorite'),

    # Search
    path('search/', views.search_cards, name='search_cards'),

    # Spaced Repetition
    path('study/', views.spaced_repetition_study, name='spaced_repetition_study'),

    # Auth
    path('register/', views.register, name='register'),
    path('login/', views.custom_login, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),

    # AI Features
    path('ai/generate/', views.ai_generator, name='ai_generator'),
    path('ai/generate-ajax/', views.ai_generate_ajax, name='ai_generate_ajax'),
    path('ai/save-generated/', views.ai_save_generated, name='ai_save_generated'),
    path('ai/chat-ajax/', views.ai_chat_ajax, name='ai_chat_ajax'),
    path('ai/explain-ajax/', views.ai_explain_ajax, name='ai_explain_ajax'),
]
