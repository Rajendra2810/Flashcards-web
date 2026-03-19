from django import forms
from .models import Question, FlashcardSet


class FlashcardSetForm(forms.ModelForm):
    class Meta:
        model = FlashcardSet
        fields = ['name', 'description', 'color']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Python Basics, Data Structures…'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Short description (optional)'
            }),
            'color': forms.Select(attrs={'class': 'form-control'}),
        }


class QuestionForm(forms.ModelForm):
    CORRECT_OPTION_CHOICES = [
        ('a', 'Option A'),
        ('b', 'Option B'),
        ('c', 'Option C'),
        ('d', 'Option D'),
    ]
    correct_option = forms.ChoiceField(
        choices=CORRECT_OPTION_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=False
    )

    class Meta:
        model = Question
        fields = [
            'category', 'text', 'type', 'answer_text',
            'option_a', 'option_b', 'option_c', 'option_d',
            'question_image', 'question_audio', 'question_video',
            'answer_image', 'answer_audio', 'answer_video',
            'correct_option',
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter question / front of flashcard'
            }),
            'type': forms.Select(attrs={'class': 'form-control', 'id': 'id_type'}),
            'answer_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter the correct answer'
            }),
            'option_a': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Option A'}),
            'option_b': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Option B'}),
            'option_c': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Option C'}),
            'option_d': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Option D'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['category'].queryset = FlashcardSet.objects.filter(user=user)
        self.fields['category'].required = False
        self.fields['category'].empty_label = '— No Category —'

    def clean(self):
        cleaned = super().clean()
        qtype = cleaned.get('type')
        if qtype == 'text' and not cleaned.get('answer_text'):
            raise forms.ValidationError('Provide the correct text answer for text questions.')
        if qtype == 'mcq':
            missing = [f for f in ['option_a', 'option_b', 'option_c', 'option_d']
                       if not cleaned.get(f)]
            if missing:
                raise forms.ValidationError('Provide all four options for MCQ questions.')
            if cleaned.get('correct_option') not in ['a', 'b', 'c', 'd']:
                raise forms.ValidationError('Correct option must be one of: a, b, c, d.')
        return cleaned