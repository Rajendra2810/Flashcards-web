from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, timedelta


class FlashcardSet(models.Model):
    """A category / deck of flashcards."""
    COLOR_CHOICES = [
        ('#6366f1', 'Indigo'),
        ('#8b5cf6', 'Purple'),
        ('#ec4899', 'Pink'),
        ('#ef4444', 'Red'),
        ('#f59e0b', 'Amber'),
        ('#10b981', 'Emerald'),
        ('#3b82f6', 'Blue'),
        ('#06b6d4', 'Cyan'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='flashcard_sets')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=10, choices=COLOR_CHOICES, default='#6366f1')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def card_count(self):
        return self.questions.count()

    def due_count(self):
        return self.questions.filter(next_review__lte=date.today()).count()


class Question(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    category = models.ForeignKey(
        FlashcardSet, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='questions'
    )

    QUESTION_TYPES = (
        ('mcq', 'Multiple Choice Question'),
        ('text', 'Text Question'),
    )
    text = models.CharField(max_length=500)
    type = models.CharField(max_length=10, choices=QUESTION_TYPES, default='text')

    # Text answer
    answer_text = models.CharField(max_length=500, blank=True)

    # MCQ
    option_a = models.CharField(max_length=255, blank=True)
    option_b = models.CharField(max_length=255, blank=True)
    option_c = models.CharField(max_length=255, blank=True)
    option_d = models.CharField(max_length=255, blank=True)
    correct_option = models.CharField(max_length=1, blank=True)  # 'a','b','c','d'

    # Media
    question_image = models.ImageField(upload_to='quiz/question_images/', blank=True, null=True)
    question_audio = models.FileField(upload_to='quiz/question_audios/', blank=True, null=True)
    question_video = models.FileField(upload_to='quiz/question_videos/', blank=True, null=True)
    answer_image = models.ImageField(upload_to='quiz/answer_images/', blank=True, null=True)
    answer_audio = models.FileField(upload_to='quiz/answer_audio/', blank=True, null=True)
    answer_video = models.FileField(upload_to='quiz/answer_videos/', blank=True, null=True)

    # Favorites
    is_favorite = models.BooleanField(default=False)

    # Spaced repetition fields
    difficulty = models.IntegerField(default=3)          # 1 (easy) – 5 (hard)
    times_reviewed = models.IntegerField(default=0)
    times_correct = models.IntegerField(default=0)
    last_reviewed = models.DateTimeField(null=True, blank=True)
    next_review = models.DateField(default=date.today)

    def __str__(self):
        return self.text[:60]

    def accuracy(self):
        if self.times_reviewed == 0:
            return 0
        return round((self.times_correct / self.times_reviewed) * 100)

    def update_spaced_repetition(self, correct: bool):
        """Adjust difficulty and schedule next review based on correctness."""
        self.times_reviewed += 1
        if correct:
            self.times_correct += 1
            self.difficulty = max(1, self.difficulty - 1)
        else:
            self.difficulty = min(5, self.difficulty + 1)

        # Days to next review: [1, 3, 7, 14, 30] mapped to difficulty 5..1
        interval_map = {1: 30, 2: 14, 3: 7, 4: 3, 5: 1}
        days = interval_map.get(self.difficulty, 1)
        self.next_review = date.today() + timedelta(days=days)
        self.last_reviewed = timezone.now()
        self.save()


class StudySession(models.Model):
    """Records a single study session (one answered card)."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_sessions')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='sessions')
    answered_on = models.DateField(default=date.today)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} – {self.question} – {'✓' if self.is_correct else '✗'}"
