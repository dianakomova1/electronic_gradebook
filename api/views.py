"""
API Views (ViewSets) for DRF endpoints.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from django.db.models import Avg, Count, Q

from core.models import (
    CustomUser, AcademicGroup, StudentGroup, Discipline, GradeRecord
)
from core.utils import (
    calculate_average_grade, get_academic_status, get_teacher_statistics
)
from .serializers import (
    CustomUserSerializer, UserRegistrationSerializer, AcademicGroupSerializer,
    StudentGroupSerializer, DisciplineSerializer, DisciplineDetailSerializer,
    GradeRecordSerializer, StudentGradesSerializer, StudentStatisticsSerializer,
    TeacherStatisticsSerializer
)
from .permissions import IsStudent, IsTeacher, IsTeacherOrReadOnly, IsOwnerOrTeacher


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for User management."""

    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Filter based on user role."""
        if self.request.user.is_superuser:
            return CustomUser.objects.all()
        return CustomUser.objects.filter(id=self.request.user.id)

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        """User registration endpoint."""
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                CustomUserSerializer(user).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user profile."""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[IsStudent])
    def statistics(self, request):
        """Get student statistics."""
        average_grade = calculate_average_grade(request.user)
        total_grades = GradeRecord.objects.filter(student=request.user).count()
        exam_grades = GradeRecord.objects.filter(student=request.user, is_exam=True).count()
        current_grades = GradeRecord.objects.filter(student=request.user, is_exam=False).count()

        data = {
            'average_grade': round(average_grade, 2),
            'total_grades': total_grades,
            'exam_grades': exam_grades,
            'current_grades': current_grades,
            'academic_status': get_academic_status(average_grade),
        }

        serializer = StudentStatisticsSerializer(data)
        return Response(serializer.data)


class AcademicGroupViewSet(viewsets.ModelViewSet):
    """ViewSet for Academic Group management."""

    queryset = AcademicGroup.objects.all()
    serializer_class = AcademicGroupSerializer
    permission_classes = [IsAuthenticated, IsTeacherOrReadOnly]
    filterset_fields = ['academic_year', 'name']
    search_fields = ['name', 'code']
    ordering_fields = ['academic_year', 'name']
    ordering = ['-academic_year', 'name']

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated])
    def students(self, request, pk=None):
        """Get all students in a group."""
        group = self.get_object()
        students = StudentGroup.objects.filter(
            group=group,
            is_active=True
        ).select_related('student')

        serializer = StudentGroupSerializer(students, many=True)
        return Response(serializer.data)


class StudentGroupViewSet(viewsets.ModelViewSet):
    """ViewSet for StudentGroup management."""

    queryset = StudentGroup.objects.all()
    serializer_class = StudentGroupSerializer
    permission_classes = [IsAuthenticated, IsTeacherOrReadOnly]

    @action(detail=False, methods=['get'], permission_classes=[IsStudent])
    def my_group(self, request):
        """Get current student's group."""
        try:
            student_group = StudentGroup.objects.get(
                student=request.user,
                is_active=True
            )
            serializer = self.get_serializer(student_group)
            return Response(serializer.data)
        except StudentGroup.DoesNotExist:
            return Response(
                {'detail': 'Student group not found.'},
                status=status.HTTP_404_NOT_FOUND
            )


class DisciplineViewSet(viewsets.ModelViewSet):
    """ViewSet for Discipline management."""

    queryset = Discipline.objects.all()
    permission_classes = [IsAuthenticated, IsTeacherOrReadOnly]
    filterset_fields = ['semester', 'academic_year']
    search_fields = ['name', 'code']
    ordering_fields = ['academic_year', 'semester', 'name']
    ordering = ['-academic_year', 'semester', 'name']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DisciplineDetailSerializer
        return DisciplineSerializer

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated])
    def students(self, request, pk=None):
        """Get all students in a discipline."""
        discipline = self.get_object()
        students = CustomUser.objects.filter(
            student_groups__group__in=discipline.groups.all(),
            role='student',
            student_groups__is_active=True
        ).distinct()

        serializer = CustomUserSerializer(students, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[IsStudent])
    def my_disciplines(self, request):
        """Get disciplines for current student."""
        try:
            student_group = StudentGroup.objects.get(
                student=request.user,
                is_active=True
            )
            disciplines = Discipline.objects.filter(
                groups=student_group.group
            )
            serializer = self.get_serializer(disciplines, many=True)
            return Response(serializer.data)
        except StudentGroup.DoesNotExist:
            return Response(
                {'detail': 'No disciplines found.'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['get'], permission_classes=[IsTeacher])
    def teaching(self, request):
        """Get disciplines taught by current teacher."""
        disciplines = Discipline.objects.filter(teachers=request.user)
        serializer = self.get_serializer(disciplines, many=True)
        return Response(serializer.data)


class GradeRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for Grade Record management."""

    queryset = GradeRecord.objects.all()
    serializer_class = GradeRecordSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrTeacher]
    filterset_fields = ['student', 'discipline', 'is_exam', 'grade_date']
    search_fields = ['student__username', 'discipline__name']
    ordering_fields = ['-grade_date', 'student', 'discipline']
    ordering = ['-grade_date']

    def get_queryset(self):
        """Filter based on user role."""
        user = self.request.user

        if user.is_teacher():
            return GradeRecord.objects.filter(
                discipline__teachers=user
            ).select_related('student', 'discipline', 'teacher')

        if user.is_student():
            return GradeRecord.objects.filter(
                student=user
            ).select_related('student', 'discipline', 'teacher')

        return GradeRecord.objects.none()

    def perform_create(self, serializer):
        """Set teacher when creating grade."""
        if self.request.user.is_teacher():
            serializer.save(teacher=self.request.user)
        else:
            raise PermissionDenied('Только преподаватель может выставлять оценки.')

    def perform_update(self, serializer):
        """Allow only teacher to update grades."""
        if self.request.user.is_teacher():
            serializer.save()
        else:
            raise PermissionDenied('Только преподаватель может изменять оценки.')

    @action(detail=False, methods=['get'], permission_classes=[IsStudent])
    def my_grades(self, request):
        """Get current student's grades."""
        grades = GradeRecord.objects.filter(student=request.user)
        serializer = StudentGradesSerializer(grades, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[IsStudent])
    def my_grades_by_semester(self, request):
        """Get current student's grades grouped by semester."""
        try:
            student_group = StudentGroup.objects.get(
                student=request.user,
                is_active=True
            )

            grades_by_semester = {}
            for semester in range(1, 9):
                disciplines = Discipline.objects.filter(
                    groups=student_group.group,
                    semester=semester
                )
                semester_grades = GradeRecord.objects.filter(
                    student=request.user,
                    discipline__in=disciplines
                )
                if semester_grades.exists():
                    serializer = StudentGradesSerializer(semester_grades, many=True)
                    grades_by_semester[f'semester_{semester}'] = serializer.data

            return Response(grades_by_semester)
        except StudentGroup.DoesNotExist:
            return Response(
                {'detail': 'No grades found.'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['get'], permission_classes=[IsTeacher])
    def statistics(self, request):
        """Get teacher's grading statistics."""
        stats = get_teacher_statistics(request.user)
        serializer = TeacherStatisticsSerializer(stats)
        return Response(serializer.data)
