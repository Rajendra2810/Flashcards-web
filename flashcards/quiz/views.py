from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login
from django.http import JsonResponse
from django.db.models import Q
from django.utils import timezone
from datetime import date, timedelta

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Question, FlashcardSet, StudySession
from .forms import QuestionForm, FlashcardSetForm
from .ai_utils import generate_flashcards_ai, get_ai_explanation, get_ai_chat_response
import random


# ─────────────────────────────────────────────
#  HOME / QUESTION LIST
# ─────────────────────────────────────────────

@login_required
def question_list(request):
    questions = Question.objects.filter(user=request.user)

    # Filters
    search_q = request.GET.get('q', '').strip()
    fav_filter = request.GET.get('fav', '')
    cat_filter = request.GET.get('cat', '')

    if search_q:
        questions = questions.filter(
            Q(text__icontains=search_q) |
            Q(answer_text__icontains=search_q)
        )
    if fav_filter == '1':
        questions = questions.filter(is_favorite=True)
    if cat_filter:
        questions = questions.filter(category_id=cat_filter)

    questions = questions.order_by('id')
    categories = FlashcardSet.objects.filter(user=request.user)
    return render(request, 'quiz/question_list.html', {
        'questions': questions,
        'categories': categories,
        'search_q': search_q,
        'fav_filter': fav_filter,
        'cat_filter': cat_filter,
    })


@login_required
def question_add(request):
    if request.method == 'POST':
        form = QuestionForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            question = form.save(commit=False)
            question.user = request.user
            question.save()
            messages.success(request, 'Flashcard added successfully!')
            return redirect('question_list')
    else:
        form = QuestionForm(user=request.user)
    return render(request, 'quiz/question_form.html', {'form': form})


@login_required
def question_edit(request, pk):
    question = get_object_or_404(Question, pk=pk, user=request.user)
    if request.method == 'POST':
        form = QuestionForm(request.POST, request.FILES, instance=question, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Flashcard updated!')
            return redirect('question_list')
    else:
        form = QuestionForm(instance=question, user=request.user)
    return render(request, 'quiz/question_form.html', {'form': form, 'edit': True})


@login_required
def question_delete(request, pk):
    question = get_object_or_404(Question, pk=pk, user=request.user)
    if request.method == 'POST':
        question.delete()
        messages.success(request, 'Flashcard deleted.')
    return redirect('question_list')


# ─────────────────────────────────────────────
#  FLASHCARD SETS (CATEGORIES)
# ─────────────────────────────────────────────

@login_required
def flashcard_set_list(request):
    sets = FlashcardSet.objects.filter(user=request.user).order_by('name')
    return render(request, 'quiz/flashcard_set_list.html', {'sets': sets})


@login_required
def flashcard_set_create(request):
    if request.method == 'POST':
        form = FlashcardSetForm(request.POST)
        if form.is_valid():
            fs = form.save(commit=False)
            fs.user = request.user
            fs.save()
            messages.success(request, f'Set "{fs.name}" created!')
            return redirect('flashcard_set_detail', pk=fs.pk)
    else:
        form = FlashcardSetForm()
    return render(request, 'quiz/flashcard_set_form.html', {'form': form})


@login_required
def flashcard_set_detail(request, pk):
    fs = get_object_or_404(FlashcardSet, pk=pk, user=request.user)
    cards = fs.questions.all().order_by('id')
    return render(request, 'quiz/flashcard_set_detail.html', {'fs': fs, 'cards': cards})


@login_required
def flashcard_set_delete(request, pk):
    fs = get_object_or_404(FlashcardSet, pk=pk, user=request.user)
    if request.method == 'POST':
        fs.delete()
        messages.success(request, 'Set deleted.')
    return redirect('flashcard_set_list')


# ─────────────────────────────────────────────
#  PRACTICE (FLIP CARD)
# ─────────────────────────────────────────────

@login_required
def practice(request, pk):
    question = get_object_or_404(Question, pk=pk, user=request.user)
    streak = int(request.session.get('streak', 0) or 0)
    best_streak = int(request.session.get('best_streak', 0) or 0)
    return render(request, 'quiz/practice.html', {
        'q': question,
        'streak': streak,
        'best_streak': best_streak,
    })


@login_required
def check_answer(request, pk):
    question = get_object_or_404(Question, pk=pk, user=request.user)
    if request.method != 'POST':
        return redirect('practice', pk=pk)

    user_answer = request.POST.get('answer', '').strip()
    is_correct = False
    correct = ''

    if question.type == 'text':
        correct = (question.answer_text or '').strip()
        is_correct = user_answer.lower() == correct.lower()
    else:
        correct = question.correct_option
        is_correct = user_answer.lower() == (question.correct_option or '').lower()

    # Update streak
    streak = int(request.session.get('streak', 0) or 0)
    best_streak = int(request.session.get('best_streak', 0) or 0)
    if is_correct:
        streak += 1
        new_best = streak > best_streak
        if new_best:
            best_streak = streak
    else:
        new_best = False
        streak = 0
    request.session['streak'] = streak
    request.session['best_streak'] = best_streak

    # Update spaced repetition & log session
    question.update_spaced_repetition(is_correct)
    StudySession.objects.create(user=request.user, question=question, is_correct=is_correct)

    return render(request, 'quiz/result.html', {
        'q': question,
        'user_answer': user_answer,
        'is_correct': is_correct,
        'correct': correct,
        'streak': streak,
        'best_streak': best_streak,
        'new_best': new_best,
    })


# ─────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────

@login_required
def dashboard(request):
    total_cards = Question.objects.filter(user=request.user).count()

    today = date.today()
    sessions_today = StudySession.objects.filter(user=request.user, answered_on=today)
    studied_today = sessions_today.count()
    correct_today = sessions_today.filter(is_correct=True).count()
    accuracy_today = round((correct_today / studied_today * 100) if studied_today else 0)

    # Streak: count consecutive days with at least one study session
    streak = 0
    check_date = today
    # If haven't studied today yet, check starting from yesterday to see if streak is still active
    if not StudySession.objects.filter(user=request.user, answered_on=today).exists():
        check_date -= timedelta(days=1)

    while True:
        if StudySession.objects.filter(user=request.user, answered_on=check_date).exists():
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    # Overall accuracy
    all_sessions = StudySession.objects.filter(user=request.user)
    total_sessions = all_sessions.count()
    total_correct = all_sessions.filter(is_correct=True).count()
    overall_accuracy = round((total_correct / total_sessions * 100) if total_sessions else 0)

    # Due cards
    due_cards = Question.objects.filter(user=request.user, next_review__lte=today).count()

    # Favorites
    favorites_count = Question.objects.filter(user=request.user, is_favorite=True).count()

    # Recent sessions (last 5)
    recent_sessions = StudySession.objects.filter(
        user=request.user
    ).select_related('question').order_by('-id')[:8]

    return render(request, 'quiz/dashboard.html', {
        'total_cards': total_cards,
        'studied_today': studied_today,
        'accuracy_today': accuracy_today,
        'streak': streak,
        'overall_accuracy': overall_accuracy,
        'due_cards': due_cards,
        'favorites_count': favorites_count,
        'recent_sessions': recent_sessions,
    })


# ─────────────────────────────────────────────
#  QUIZ MODE
# ─────────────────────────────────────────────

@login_required
def quiz_mode(request):
    """Show a random flashcard in quiz (MCQ) format."""
    cat_id = request.GET.get('cat', '')
    qs = Question.objects.filter(user=request.user)
    if cat_id:
        qs = qs.filter(category_id=cat_id)

    cards = list(qs)
    if not cards:
        messages.info(request, 'Add some flashcards first to start a quiz.')
        return redirect('question_list')

    question = random.choice(cards)

    # Build 4 choices: correct + 3 wrong distractors
    if question.type == 'mcq':
        choices = [
            ('a', question.option_a),
            ('b', question.option_b),
            ('c', question.option_c),
            ('d', question.option_d),
        ]
        correct_label = question.correct_option
    else:
        # For text questions, create fake choices from other cards' answers
        other_answers = list(
            Question.objects.filter(user=request.user, type='text')
            .exclude(pk=question.pk)
            .values_list('answer_text', flat=True)
        )
        random.shuffle(other_answers)
        distractors = other_answers[:3]
        while len(distractors) < 3:
            distractors.append('—')
        pool = [(question.answer_text, True)] + [(d, False) for d in distractors]
        random.shuffle(pool)
        choices = [(chr(97 + i), pool[i][0]) for i in range(4)]
        correct_label = next(
            chr(97 + i) for i, (_, is_right) in enumerate(pool) if is_right
        )

    categories = FlashcardSet.objects.filter(user=request.user)
    return render(request, 'quiz/quiz_mode.html', {
        'question': question,
        'choices': choices,
        'correct_label': correct_label,
        'categories': categories,
        'cat_id': cat_id,
        'score': request.session.get('quiz_score', 0),
        'answered': request.session.get('quiz_answered', 0),
    })


@login_required
def quiz_answer(request, pk):
    """Handle a quiz mode answer submission."""
    question = get_object_or_404(Question, pk=pk, user=request.user)
    if request.method == 'POST':
        user_answer = request.POST.get('answer', '').strip().lower()
        correct_label = request.POST.get('correct_label', '').strip().lower()
        is_correct = user_answer == correct_label
        question.update_spaced_repetition(is_correct)
        StudySession.objects.create(user=request.user, question=question, is_correct=is_correct)

        score = request.session.get('quiz_score', 0)
        answered = request.session.get('quiz_answered', 0)
        if is_correct:
            score += 1
        answered += 1
        request.session['quiz_score'] = score
        request.session['quiz_answered'] = answered

        return JsonResponse({
            'is_correct': is_correct,
            'correct_label': correct_label,
            'score': score,
            'answered': answered,
        })
    return JsonResponse({'error': 'Invalid method'}, status=405)


@login_required
def quiz_reset(request):
    request.session['quiz_score'] = 0
    request.session['quiz_answered'] = 0
    return redirect('quiz_mode')


# ─────────────────────────────────────────────
#  FAVORITES
# ─────────────────────────────────────────────

@login_required
def toggle_favorite(request, pk):
    question = get_object_or_404(Question, pk=pk, user=request.user)
    question.is_favorite = not question.is_favorite
    question.save(update_fields=['is_favorite'])
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'is_favorite': question.is_favorite})
    return redirect(request.META.get('HTTP_REFERER', 'question_list'))


# ─────────────────────────────────────────────
#  SEARCH
# ─────────────────────────────────────────────

@login_required
def search_cards(request):
    q = request.GET.get('q', '').strip()
    results = []
    if q:
        cards = Question.objects.filter(
            user=request.user
        ).filter(Q(text__icontains=q) | Q(answer_text__icontains=q))[:20]
        results = [{'id': c.pk, 'text': c.text, 'type': c.get_type_display()} for c in cards]
    return JsonResponse({'results': results})


# ─────────────────────────────────────────────
#  SPACED REPETITION — DUE CARDS
# ─────────────────────────────────────────────

@login_required
def spaced_repetition_study(request):
    today = date.today()
    due_cards = Question.objects.filter(user=request.user, next_review__lte=today).order_by('difficulty')
    if not due_cards.exists():
        messages.info(request, 'No cards due for review today. Great job keeping up!')
        return redirect('dashboard')
    # Study first due card
    card = due_cards.first()
    return redirect('practice', pk=card.pk)


# ─────────────────────────────────────────────
#  AUTH
# ─────────────────────────────────────────────

def register(request):
    if request.user.is_authenticated:
        return redirect('question_list')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Account created.')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'quiz/register.html', {'form': form})


def custom_login(request):
    if request.user.is_authenticated:
        return redirect('question_list')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            remember_me = request.POST.get('remember_me')
            request.session.set_expiry(0 if not remember_me else 1209600)
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'success', 'redirect': '/dashboard/'})
            return redirect('dashboard')
        else:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'errors': form.errors})
    else:
        form = AuthenticationForm()
    return render(request, 'quiz/login.html', {'form': form})

# ── AI Features ──

@login_required
def ai_generator(request):
    """Page for generating flashcards with AI."""
    sets = FlashcardSet.objects.filter(user=request.user)
    return render(request, 'quiz/ai_generator.html', {'sets': sets})

@login_required
@require_POST
def ai_generate_ajax(request):
    """AJAX endpoint for AI generation."""
    topic = request.POST.get('topic')
    if not topic:
        return JsonResponse({'error': 'No topic provided'}, status=400)
    
    cards = generate_flashcards_ai(topic)
    return JsonResponse({'cards': cards})

@login_required
@require_POST
def ai_save_generated(request):
    """Saves generated cards to the database."""
    import json
    cards_data = request.POST.get('cards')
    set_id = request.POST.get('set_id')
    
    if not cards_data:
        return JsonResponse({'error': 'No cards to save'}, status=400)
    
    cards = json.loads(cards_data)
    fs = None
    if set_id:
        fs = get_object_or_404(FlashcardSet, pk=set_id, user=request.user)
        
    count = 0
    for c in cards:
        Question.objects.create(
            user=request.user,
            category=fs,
            text=c['question'],
            answer_text=c['answer'],
            type='text'
        )
        count += 1
        
    return JsonResponse({'success': True, 'count': count})

@login_required
@require_POST
def ai_chat_ajax(request):
    """AI Chatbot endpoint."""
    message = request.POST.get('message')
    context = request.POST.get('context')
    if not message:
        return JsonResponse({'error': 'No message'}, status=400)
    
    response = get_ai_chat_response(message, context)
    return JsonResponse({'response': response})

@login_required
@require_POST
def ai_explain_ajax(request):
    """AI Answer explanation endpoint."""
    question_id = request.POST.get('question_id')
    user_answer = request.POST.get('user_answer')
    
    q = get_object_or_404(Question, pk=question_id, user=request.user)
    correct = q.answer_text if q.type == 'text' else getattr(q, f"option_{q.correct_option}")
    
    explanation = get_ai_explanation(q.text, user_answer, correct)
    return JsonResponse({'explanation': explanation})
