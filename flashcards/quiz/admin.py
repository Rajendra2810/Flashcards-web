from django.contrib import admin
from .models import Question, FlashcardSet, StudySession


@admin.register(FlashcardSet)
class FlashcardSetAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'color', 'card_count', 'created_at')
    list_filter = ('user',)
    search_fields = ('name', 'description')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'user', 'category', 'type', 'is_favorite', 'difficulty', 'times_reviewed', 'next_review')
    list_filter = ('type', 'is_favorite', 'difficulty', 'user')
    search_fields = ('text', 'answer_text')


@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'question', 'answered_on', 'is_correct')
    list_filter = ('is_correct', 'answered_on', 'user')