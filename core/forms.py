"""
Forms for core application.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.utils.translation import gettext_lazy as _

from .models import CustomUser, GradeRecord, Discipline, StudentGroup, AcademicGroup


class CustomUserCreationForm(UserCreationForm):
    """Form for creating new users with role selection."""

    academic_group = forms.ModelChoiceField(
        queryset=AcademicGroup.objects.all(),
        required=False,
        empty_label=_('Выберите группу'),
        label=_('Группа'),
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )

    role = forms.ChoiceField(
        choices=CustomUser.ROLE_CHOICES,
        initial='student',
        label=_('Роль'),
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )

    class Meta:
        model = CustomUser
        fields = (
            'username',
            'email',
            'first_name',
            'last_name',
            'role',
            'academic_group',
            'password1',
            'password2',
        )
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Имя пользователя'),
                'autofocus': True,
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': _('Электронная почта'),
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Имя'),
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Фамилия'),
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': _('Пароль')})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': _('Подтверждение пароля')})
        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        academic_group = cleaned_data.get('academic_group')

        if role == 'student' and not academic_group:
            self.add_error('academic_group', _('Для студента необходимо выбрать группу.'))

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=commit)

        if commit:
            academic_group = self.cleaned_data.get('academic_group')
            if user.role == 'student' and academic_group:
                StudentGroup.objects.create(
                    student=user,
                    group=academic_group,
                    is_active=True,
                )

        return user


class CustomUserChangeForm(UserChangeForm):
    """Form for editing existing users."""

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'profile_image', 'role')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_image': forms.FileInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-control'}),
        }


class GradeRecordForm(forms.ModelForm):
    """Form for creating/editing grade records."""

    class Meta:
        model = GradeRecord
        fields = ('student', 'discipline', 'grade', 'is_exam', 'notes')
        widgets = {
            'student': forms.Select(attrs={'class': 'form-control'}),
            'discipline': forms.Select(attrs={'class': 'form-control'}),
            'grade': forms.Select(attrs={'class': 'form-control'}),
            'is_exam': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': _('Примечания'),
            }),
        }


class QuickGradeForm(forms.Form):
    """Quick form for adding grade without discipline selection."""

    grade = forms.IntegerField(
        label=_('Оценка'),
        widget=forms.Select(choices=GradeRecord.GRADE_CHOICES, attrs={
            'class': 'form-control form-control-sm',
        })
    )

    is_exam = forms.BooleanField(
        required=False,
        label=_('Экзаменационная оценка'),
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    notes = forms.CharField(
        required=False,
        label=_('Примечания'),
        widget=forms.Textarea(attrs={
            'class': 'form-control form-control-sm',
            'rows': 2,
            'placeholder': _('Примечания'),
        })
    )


class DisciplineFilterForm(forms.Form):
    """Form for filtering disciplines by semester."""

    semester = forms.MultipleChoiceField(
        choices=Discipline.SEMESTER_CHOICES,
        required=False,
        label=_('Семестры'),
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input',
        })
    )

    is_exam = forms.NullBooleanField(
        required=False,
        label=_('Только с экзаменом'),
        widget=forms.NullBooleanSelect(attrs={
            'class': 'form-control',
        })
    )


class GroupSelectionForm(forms.Form):
    """Form for selecting academic group."""

    group = forms.ModelChoiceField(
        queryset=StudentGroup.objects.select_related('group'),
        empty_label=_('Выберите группу'),
        label=_('Группа'),
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user.is_teacher():
            self.fields['group'].queryset = StudentGroup.objects.filter(
                group__disciplines__teachers=user
            ).select_related('group').distinct()
