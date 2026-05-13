"""
Views for core application (MVC - Template rendering).
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.db.models import Avg, Q

from .models import CustomUser, GradeRecord, Discipline, StudentGroup, AcademicGroup
from .forms import CustomUserCreationForm, CustomUserChangeForm, GradeRecordForm, QuickGradeForm
from .utils import (
    calculate_average_grade,
    get_student_grades_by_semester,
    get_academic_status,
    get_teacher_statistics,
    get_group_statistics,
)


def index(request):
    """Landing page / redirect to dashboard based on user role."""
    if request.user.is_authenticated:
        if request.user.is_student():
            return redirect('core:student_dashboard')
        elif request.user.is_teacher():
            return redirect('core:teacher_dashboard')
    return redirect('core:login')


@require_http_methods(['GET', 'POST'])
def register(request):
    """User registration view."""
    if request.user.is_authenticated:
        return redirect('core:index')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Регистрация успешна! Пожалуйста, войдите в систему.')
            return redirect('core:login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = CustomUserCreationForm()

    return render(request, 'registration/register.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def login_view(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect('core:index')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.get_full_name() or user.username}!')
            return redirect('core:index')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль.')

    return render(request, 'registration/login.html')


@login_required
def logout_view(request):
    """User logout view."""
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы.')
    return redirect('core:login')


@login_required
def profile(request):
    """User profile view."""
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен.')
            return redirect('core:profile')
    else:
        form = CustomUserChangeForm(instance=request.user)

    return render(request, 'profile.html', {'form': form})


@login_required
def student_dashboard(request):
    """Student dashboard view."""
    if not request.user.is_student():
        messages.error(request, 'Доступ запрещен.')
        return redirect('core:index')

    try:
        student_group = StudentGroup.objects.get(
            student=request.user,
            is_active=True
        ).group
    except StudentGroup.DoesNotExist:
        student_group = None

    average_grade = calculate_average_grade(request.user)
    academic_status = get_academic_status(average_grade)

    grades_by_semester = get_student_grades_by_semester(request.user)

    context = {
        'student_group': student_group,
        'average_grade': round(average_grade, 2),
        'academic_status': academic_status,
        'grades_by_semester': grades_by_semester,
    }

    return render(request, 'student/dashboard.html', context)


@login_required
def student_grades(request):
    """Student grades view with semester filtering."""
    if not request.user.is_student():
        messages.error(request, 'Доступ запрещен.')
        return redirect('core:index')

    try:
        student_group = StudentGroup.objects.get(
            student=request.user,
            is_active=True
        ).group
    except StudentGroup.DoesNotExist:
        student_group = None

    selected_semesters = request.GET.getlist('semester')
    if not selected_semesters:
        selected_semesters = list(range(1, 9))
    else:
        selected_semesters = [int(s) for s in selected_semesters]

    grades_by_semester = get_student_grades_by_semester(request.user)

    filtered_grades = {
        semester: grades
        for semester, grades in grades_by_semester.items()
        if semester in selected_semesters
    }

    all_semesters = Discipline.SEMESTER_CHOICES

    context = {
        'student_group': student_group,
        'grades_by_semester': filtered_grades,
        'all_semesters': all_semesters,
        'selected_semesters': selected_semesters,
    }

    return render(request, 'student/grades.html', context)


@login_required
def teacher_dashboard(request):
    """Teacher dashboard view."""
    if not request.user.is_teacher():
        messages.error(request, 'Доступ запрещен.')
        return redirect('core:index')

    groups = AcademicGroup.objects.filter(
        disciplines__teachers=request.user
    ).distinct()

    statistics = get_teacher_statistics(request.user)

    context = {
        'groups': groups,
        'statistics': statistics,
    }

    return render(request, 'teacher/dashboard.html', context)


@login_required
def teacher_grade_entry(request, group_id=None):
    """Teacher grade entry view."""
    if not request.user.is_teacher():
        messages.error(request, 'Доступ запрещен.')
        return redirect('core:index')

    groups = AcademicGroup.objects.filter(
        disciplines__teachers=request.user
    ).distinct()

    selected_group = None
    disciplines = []
    students = []

    if group_id:
        selected_group = get_object_or_404(AcademicGroup, id=group_id, disciplines__teachers=request.user)
        disciplines = Discipline.objects.filter(
            groups=selected_group,
            teachers=request.user
        )
        students = CustomUser.objects.filter(
            student_groups__group=selected_group,
            student_groups__is_active=True,
            role='student'
        ).order_by('last_name', 'first_name')

    context = {
        'groups': groups,
        'selected_group': selected_group,
        'disciplines': disciplines,
        'students': students,
    }

    return render(request, 'teacher/grade_entry.html', context)


@login_required
@require_http_methods(['POST'])
def add_grade(request, student_id, discipline_id):
    """Add or update grade via AJAX/POST."""
    if not request.user.is_teacher():
        return render(request, 'error.html', {'message': 'Доступ запрещен.'}, status=403)

    student = get_object_or_404(CustomUser, id=student_id, role='student')
    discipline = get_object_or_404(Discipline, id=discipline_id)

    if discipline not in request.user.disciplines_taught.all():
        return render(request, 'error.html', {'message': 'Доступ запрещен.'}, status=403)

    grade = request.POST.get('grade')
    is_exam = request.POST.get('is_exam') == 'on'
    notes = request.POST.get('notes', '')

    if not grade or not grade.isdigit() or not (0 <= int(grade) <= 5):
        return render(request, 'error.html', {'message': 'Неверная оценка.'}, status=400)

    grade_record, created = GradeRecord.objects.update_or_create(
        student=student,
        discipline=discipline,
        is_exam=is_exam,
        defaults={
            'teacher': request.user,
            'grade': int(grade),
            'notes': notes,
        }
    )

    messages.success(request, f"Оценка для {student.get_full_name()} по {discipline.name} успешно {'добавлена' if created else 'обновлена'}.")

    return redirect('core:teacher_grade_entry', group_id=request.POST.get('group_id'))


@login_required
def test_data_view(request):
    """View to generate test data (only for development)."""
    if not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Доступ запрещен.'}, status=403)

    if request.method == 'POST':
        # Generate test data logic here
        messages.success(request, 'Тестовые данные созданы.')
        return redirect('core:admin:index')

    return render(request, 'test_data.html')
