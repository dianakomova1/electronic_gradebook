"""
Admin configuration for core application.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import CustomUser, AcademicGroup, StudentGroup, Discipline, GradeRecord


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """Admin for CustomUser model."""

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Личная информация'), {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'profile_image')
        }),
        (_('Роль и права'), {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        (_('Важные даты'), {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')
        }),
    )
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')
    list_display = ('username', 'get_full_name', 'email', 'role', 'is_active', 'created_at')
    list_filter = ('role', 'is_active', 'is_staff', 'created_at')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-created_at',)


@admin.register(AcademicGroup)
class AcademicGroupAdmin(admin.ModelAdmin):
    """Admin for AcademicGroup model."""

    list_display = ('name', 'code', 'academic_year', 'specialization', 'created_at')
    list_filter = ('academic_year', 'created_at')
    search_fields = ('name', 'code', 'specialization')
    ordering = ('-academic_year', 'name')
    readonly_fields = ('created_at',)
    fieldsets = (
        (None, {
            'fields': ('name', 'code', 'academic_year')
        }),
        (_('Дополнительно'), {
            'fields': ('specialization', 'description', 'created_at')
        }),
    )


@admin.register(StudentGroup)
class StudentGroupAdmin(admin.ModelAdmin):
    """Admin for StudentGroup model."""

    list_display = ('student', 'group', 'joined_date', 'is_active')
    list_filter = ('group', 'is_active', 'joined_date')
    search_fields = ('student__username', 'student__email', 'group__name')
    ordering = ('group', 'student')
    readonly_fields = ('joined_date',)


@admin.register(Discipline)
class DisciplineAdmin(admin.ModelAdmin):
    """Admin for Discipline model."""

    list_display = ('name', 'code', 'semester', 'academic_year', 'hours', 'credits', 'created_at')
    list_filter = ('academic_year', 'semester', 'is_exam', 'is_credit', 'created_at')
    search_fields = ('name', 'code')
    ordering = ('-academic_year', 'semester', 'name')
    readonly_fields = ('created_at',)
    filter_horizontal = ('groups', 'teachers')
    fieldsets = (
        (None, {
            'fields': ('name', 'code', 'description')
        }),
        (_('Период обучения'), {
            'fields': ('semester', 'academic_year')
        }),
        (_('Учебные параметры'), {
            'fields': ('hours', 'credits', 'is_exam', 'is_credit')
        }),
        (_('Связи'), {
            'fields': ('groups', 'teachers')
        }),
        (_('Служебная информация'), {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(GradeRecord)
class GradeRecordAdmin(admin.ModelAdmin):
    """Admin for GradeRecord model."""

    list_display = ('student', 'discipline', 'grade', 'get_grade_display_type', 'grade_date', 'teacher')
    list_filter = ('grade', 'is_exam', 'grade_date', 'discipline__semester')
    search_fields = ('student__username', 'student__email', 'discipline__name', 'teacher__username')
    ordering = ('-grade_date', '-created_at')
    readonly_fields = ('created_at', 'updated_at', 'grade_date')
    fieldsets = (
        (None, {
            'fields': ('student', 'discipline', 'teacher')
        }),
        (_('Оценка'), {
            'fields': ('grade', 'is_exam', 'grade_date')
        }),
        (_('Дополнительно'), {
            'fields': ('notes', 'created_at', 'updated_at')
        }),
    )

    def get_grade_display_type(self, obj):
        """Return formatted grade type."""
        return "Экзамен" if obj.is_exam else "Текущая"
    get_grade_display_type.short_description = _('Тип оценки')
