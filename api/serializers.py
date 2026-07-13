"""
Serializers for API endpoints.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model

from core.models import (
    CustomUser, AcademicGroup, StudentGroup, Discipline, GradeRecord
)

User = get_user_model()


class CustomUserSerializer(serializers.ModelSerializer):
    """Serializer for CustomUser model."""

    full_name = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'role', 'phone', 'profile_image', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'role', 'created_at', 'updated_at')

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""

    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = CustomUser
        fields = (
            'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name'
        )

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password': 'Пароли не совпадают.'})
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        validated_data['role'] = 'student'
        user = CustomUser.objects.create_user(**validated_data)
        return user


class AcademicGroupSerializer(serializers.ModelSerializer):
    """Serializer for AcademicGroup model."""

    class Meta:
        model = AcademicGroup
        fields = (
            'id', 'name', 'code', 'academic_year', 'specialization',
            'description', 'created_at'
        )
        read_only_fields = ('id', 'created_at')


class StudentGroupSerializer(serializers.ModelSerializer):
    """Serializer for StudentGroup model."""

    student_info = CustomUserSerializer(source='student', read_only=True)
    group_info = AcademicGroupSerializer(source='group', read_only=True)

    class Meta:
        model = StudentGroup
        fields = (
            'id', 'student', 'student_info', 'group', 'group_info',
            'joined_date', 'is_active'
        )
        read_only_fields = ('id', 'joined_date')


class DisciplineSerializer(serializers.ModelSerializer):
    """Serializer for Discipline model."""

    groups_count = serializers.SerializerMethodField()
    teachers_count = serializers.SerializerMethodField()

    class Meta:
        model = Discipline
        fields = (
            'id', 'name', 'code', 'description', 'semester', 'academic_year',
            'hours', 'credits', 'is_exam', 'is_credit', 'groups_count',
            'teachers_count', 'created_at'
        )
        read_only_fields = ('id', 'created_at')

    def get_groups_count(self, obj):
        return obj.groups.count()

    def get_teachers_count(self, obj):
        return obj.teachers.count()


class DisciplineDetailSerializer(DisciplineSerializer):
    """Detailed serializer for Discipline with related data."""

    groups = AcademicGroupSerializer(many=True, read_only=True)
    teachers = CustomUserSerializer(many=True, read_only=True)

    class Meta:
        model = Discipline
        fields = (
            'id', 'name', 'code', 'description', 'semester', 'academic_year',
            'hours', 'credits', 'is_exam', 'is_credit', 'groups', 'teachers',
            'created_at'
        )
        read_only_fields = ('id', 'created_at')


class GradeRecordSerializer(serializers.ModelSerializer):
    """Serializer for GradeRecord model."""

    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    discipline_name = serializers.CharField(source='discipline.name', read_only=True)
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    grade_display = serializers.CharField(source='get_grade_display', read_only=True)

    class Meta:
        model = GradeRecord
        fields = (
            'id', 'student', 'student_name', 'discipline', 'discipline_name',
            'teacher', 'teacher_name', 'grade', 'grade_display', 'grade_date',
            'is_exam', 'notes', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'grade_date', 'created_at', 'updated_at')


class StudentGradesSerializer(serializers.ModelSerializer):
    """Serializer for student's grades view."""

    discipline_info = DisciplineSerializer(source='discipline', read_only=True)
    grade_display = serializers.CharField(source='get_grade_display', read_only=True)

    class Meta:
        model = GradeRecord
        fields = (
            'id', 'discipline', 'discipline_info', 'grade', 'grade_display',
            'grade_date', 'is_exam', 'notes'
        )
        read_only_fields = ('id', 'grade_date', 'grade')


class StudentStatisticsSerializer(serializers.Serializer):
    """Serializer for student statistics."""

    average_grade = serializers.DecimalField(max_digits=3, decimal_places=2)
    total_grades = serializers.IntegerField()
    exam_grades = serializers.IntegerField()
    current_grades = serializers.IntegerField()
    academic_status = serializers.CharField()

    class Meta:
        fields = (
            'average_grade', 'total_grades', 'exam_grades',
            'current_grades', 'academic_status'
        )


class TeacherStatisticsSerializer(serializers.Serializer):
    """Serializer for teacher statistics."""

    total_disciplines = serializers.IntegerField()
    total_grades_given = serializers.IntegerField()
    average_grade_given = serializers.FloatField()
    students_taught = serializers.IntegerField()

    class Meta:
        fields = (
            'total_disciplines', 'total_grades_given',
            'average_grade_given', 'students_taught'
        )
