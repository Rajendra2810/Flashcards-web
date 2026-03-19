# Flashcard App - Feature Enhancement Checklist

## Phase 1: Database / Models
- [x] Add [FlashcardSet](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/models.py#7-33) model (categories)
- [x] Add `category` FK to [Question](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/models.py#35-100) model
- [x] Add `is_favorite` field to [Question](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/models.py#35-100)
- [x] Add [StudySession](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/models.py#102-111) model
- [x] Add spaced repetition fields to [Question](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/models.py#35-100)
- [x] Create & run migrations

## Phase 2: Views & URLs
- [x] Category CRUD views (list, create, detail)
- [x] Favorite toggle view (AJAX)
- [x] Study dashboard view
- [x] Quiz mode view (random MCQ from text cards)
- [x] Search view (AJAX + regular)
- [x] Spaced repetition next-card view
- [x] Update question_list view to support filtering by category/search/favorites
- [x] Update URLs

## Phase 3: Templates
- [x] [base.html](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/templates/quiz/base.html) – full dark mode, improved nav, search bar
- [x] [flashcard_set_list.html](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/templates/quiz/flashcard_set_list.html) – category grid
- [x] [flashcard_set_detail.html](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/templates/quiz/flashcard_set_detail.html) – cards in set with flip animation
- [x] [dashboard.html](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/templates/quiz/dashboard.html) – stats: total cards, studied today, accuracy, streak
- [x] [quiz_mode.html](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/templates/quiz/quiz_mode.html) – MCQ-style quiz
- [x] [question_list.html](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/templates/quiz/question_list.html) – search, favorites marker, category badge
- [x] [question_form.html](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/templates/quiz/question_form.html) – add category field
- [x] [practice.html](file:///c:/Users/bikra/OneDrive/Desktop/Django%20project/flashcards/quiz/templates/quiz/practice.html) – flip card UI

## Phase 4: UI Polish
- [x] Flip card CSS animation (3D perspective)
- [x] Modern nav with icons
- [x] Responsive grid layout
- [x] Dark/light toggle with emoji icon
- [x] Social login buttons (Google & GitHub) on login page

## Phase 5: Social Login
- [x] Verify allauth is installed
- [x] Update login page with Google/GitHub buttons (integrated safely)
- [x] Document how to set up OAuth credentials

## Phase 6: Verification
- [x] Manual verification of server startup and logic fixes
