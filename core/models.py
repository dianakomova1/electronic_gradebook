"""
Core models for electronic_gradebook application.

Includes: CustomUser, AcademicGroup, Discipline, GradeRecord
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _


class CustomUser(AbstractUser):
    """
    Custom User model with role-based access.

    Roles:
        - student: студент
        - teacher: преподаватель
        - admin: администратор
    """
    ROLE_CHOICES = (
        ('student', _('Студент')),
        ('teacher', _('Преподаватель')),
        ('admin', _('Администратор')),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='student',
        verbose_name=_('Роль'),
        db_index=True,
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name=_('Номер телефона'),
    )

    profile_image = models.ImageField(
        upload_to='profile_images/',
        blank=True,
        null=True,
        verbose_name=_('Фото профиля'),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Дата создания'),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Дата обновления'),
    )

    class Meta:
        verbose_name = _('Пользователь')
        verbose_name_plural = _('Пользователи')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['role', 'is_active']),
            models.Index(fields=['email']),
        ]

    def __str__(self) -> str:
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    def is_student(self) -> bool:
        """Check if user is a student."""
        return self.role == 'student'

    def is_teacher(self) -> bool:
        """Check if user is a teacher."""
        return self.role == 'teacher'


class AcademicGroup(models.Model):
    """
    Academic Group model representing a cohort of students.

    Example: БК-101 (курс программирования, группа 1, год обучения 1)
    """

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_('Название группы'),
        db_index=True,
        help_text=_('Например: БК-101, МЕД-201'),
    )

    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('Код группы'),
    )

    academic_year = models.CharField(
        max_length=20,
        verbose_name=_('Учебный год'),
        help_text=_('Например: 2024-2025'),
        db_index=True,
    )

    specialization = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name=_('Специализация'),
    )

    description = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Описание'),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Дата создания'),
    )

    class Meta:
        verbose_name = _('Группа')
        verbose_name_plural = _('Группы')
        ordering = ['-academic_year', 'name']
        unique_together = ('name', 'academic_year')
        indexes = [
            models.Index(fields=['academic_year', 'name']),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.academic_year})"


class StudentGroup(models.Model):
    """
    Junction model for linking students to academic groups.
    Allows tracking which students belong to which groups.
    """

    student = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='student_groups',
        limit_choices_to={'role': 'student'},
        verbose_name=_('Студент'),
    )

    group = models.ForeignKey(
        AcademicGroup,
        on_delete=models.CASCADE,
        related_name='students',
        verbose_name=_('Группа'),
    )

    joined_date = models.DateField(
        auto_now_add=True,
        verbose_name=_('Дата присоединения'),
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Активен'),
        db_index=True,
    )

    class Meta:
        verbose_name = _('Студент в группе')
        verbose_name_plural = _('Студенты в группах')
        unique_together = ('student', 'group')
        ordering = ['group', 'student']
        indexes = [
            models.Index(fields=['group', 'is_active']),
            models.Index(fields=['student', 'is_active']),
        ]

    def __str__(self) -> str:
        return f"{self.student} -> {self.group}"


class Discipline(models.Model):
    """
    Discipline (Subject) model representing courses/subjects.

    Example: Алгоритмы и структуры данных (ASD-101)
    """

    SEMESTER_CHOICES = (
        (1, _('Семестр 1')),
        (2, _('Семестр 2')),
        (3, _('Семестр 3')),
        (4, _('Семестр 4')),
        (5, _('Семестр 5')),
        (6, _('Семестр 6')),
        (7, _('Семестр 7')),
        (8, _('Семестр 8')),
    )

    name = models.CharField(
        max_length=255,
        verbose_name=_('Название дисциплины'),
        db_index=True,
    )

    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('Код дисциплины'),
        help_text=_('Например: ASD-101'),
    )

    description = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Описание'),
    )

    semester = models.IntegerField(
        choices=SEMESTER_CHOICES,
        verbose_name=_('Семестр'),
        db_index=True,
    )

    academic_year = models.CharField(
        max_length=20,
        verbose_name=_('Учебный год'),
        db_index=True,
    )

    hours = models.IntegerField(
        default=36,
        validators=[MinValueValidator(1), MaxValueValidator(500)],
        verbose_name=_('Часов'),
        help_text=_('Количество часов в курсе'),
    )

    credits = models.IntegerField(
        default=2,
        validators=[MinValueValidator(1), MaxValueValidator(30)],
        verbose_name=_('Кредиты (ECTS)'),
    )

    groups = models.ManyToManyField(
        AcademicGroup,
        related_name='disciplines',
        verbose_name=_('Группы'),
        help_text=_('Группы, изучающие эту дисциплину'),
    )

    teachers = models.ManyToManyField(
        CustomUser,
        limit_choices_to={'role': 'teacher'},
        related_name='disciplines_taught',
        verbose_name=_('Преподаватели'),
        help_text=_('Преподаватели, ведущие эту дисциплину'),
    )

    is_exam = models.BooleanField(
        default=True,
        verbose_name=_('Экзамен'),
        help_text=_('Есть ли экзамен по дисциплине'),
    )

    is_credit = models.BooleanField(
        default=False,
        verbose_name=_('Зачёт'),
        help_text=_('Есть ли зачёт по дисциплине'),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Дата создания'),
    )

    class Meta:
        verbose_name = _('Дисциплина')
        verbose_name_plural = _('Дисциплины')
        ordering = ['academic_year', 'semester', 'name']
        unique_together = ('code', 'academic_year')
        indexes = [
            models.Index(fields=['academic_year', 'semester']),
            models.Index(fields=['code']),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class GradeRecord(models.Model):
    """
    Grade Record model representing grades given to students.

    Stores individual grades for a student in a specific discipline.
    Grade scale: 0-5 (0=не явился, 1=неудовлетворительно, 2=плохо, 3=удовлетворительно,
                      4=хорошо, 5=отлично)
    """

    GRADE_CHOICES = (
        (0, _('0 - Не явился')),
        (1, _('1 - Неудовлетворительно')),
        (2, _('2 - Плохо')),
        (3, _('3 - Удовлетворительно')),
        (4, _('4 - Хорошо')),
        (5, _('5 - Отлично')),
    )

    student = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='grade_records',
        limit_choices_to={'role': 'student'},
        verbose_name=_('Студент'),
        db_index=True,
    )

    discipline = models.ForeignKey(
        Discipline,
        on_delete=models.CASCADE,
        related_name='grade_records',
        verbose_name=_('Дисциплина'),
        db_index=True,
    )

    teacher = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        related_name='grades_given',
        limit_choices_to={'role': 'teacher'},
        verbose_name=_('Преподаватель'),
    )

    grade = models.IntegerField(
        choices=GRADE_CHOICES,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name=_('Оценка'),
    )

    grade_date = models.DateField(
        auto_now_add=True,
        verbose_name=_('Дата выставления'),
        db_index=True,
    )

    is_exam = models.BooleanField(
        default=False,
        verbose_name=_('Экзаменационная оценка'),
        help_text=_('True если это экзамен, False если это текущая оценка'),
    )

    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Примечания'),
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Дата создания'),
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Дата обновления'),
    )

    class Meta:
        verbose_name = _('Оценка')
        verbose_name_plural = _('Оценки')
        ordering = ['-grade_date', '-created_at']
        unique_together = ('student', 'discipline', 'is_exam')
        indexes = [
            models.Index(fields=['student', 'discipline']),
            models.Index(fields=['discipline', 'is_exam']),
            models.Index(fields=['grade_date']),
        ]

    def __str__(self) -> str:
        grade_type = "Экзамен" if self.is_exam else "Текущая"
        return f"{self.student} - {self.discipline}: {self.get_grade_display()} ({grade_type})"

    @property
    def grade_percentage(self) -> float:
        """Calculate grade as percentage (0-100)."""
        return (self.grade / 5) * 100
