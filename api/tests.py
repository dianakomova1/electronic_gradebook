"""
Tests for API endpoints.
"""

from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model

from core.models import AcademicGroup, Discipline, GradeRecord, StudentGroup

User = get_user_model()


class UserAPITest(APITestCase):
    """Tests for User API endpoints."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            role='student'
        )

    def test_register(self):
        """Test user registration."""
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'newpass123',
            'password_confirm': 'newpass123',
            'role': 'admin',
            'first_name': 'Test',
            'last_name': 'User',
        }
        response = self.client.post(reverse('api:user-register'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.get(username='newuser').role, 'student')

    def test_get_current_user(self):
        """Test getting current user profile."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(reverse('api:user-me'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'testuser')

    def test_user_cannot_change_own_role(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            reverse('api:user-detail', kwargs={'pk': self.user.pk}),
            {'role': 'teacher'},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.role, 'student')


class DisciplineAPITest(APITestCase):
    """Tests for Discipline API endpoints."""

    def setUp(self):
        self.client = APIClient()
        self.teacher = User.objects.create_user(
            username='teacher',
            password='testpass123',
            role='teacher'
        )
        self.group = AcademicGroup.objects.create(
            name='БК-101',
            code='BK101',
            academic_year='2024-2025'
        )
        self.discipline = Discipline.objects.create(
            name='Алгоритмы',
            code='ASD-101',
            semester=1,
            academic_year='2024-2025'
        )
        self.discipline.groups.add(self.group)
        self.discipline.teachers.add(self.teacher)

    def test_list_disciplines(self):
        """Test listing disciplines."""
        self.client.force_authenticate(user=self.teacher)
        response = self.client.get(reverse('api:discipline-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data['results']), 0)

    def test_get_discipline_detail(self):
        """Test getting discipline details."""
        self.client.force_authenticate(user=self.teacher)
        response = self.client.get(
            reverse('api:discipline-detail', kwargs={'pk': self.discipline.pk})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Алгоритмы')


class GradeRecordAPITest(APITestCase):
    """Tests for Grade Record API endpoints."""

    def setUp(self):
        self.client = APIClient()
        self.student = User.objects.create_user(
            username='student',
            password='testpass123',
            role='student'
        )
        self.teacher = User.objects.create_user(
            username='teacher',
            password='testpass123',
            role='teacher'
        )
        self.group = AcademicGroup.objects.create(
            name='БК-101',
            code='BK101',
            academic_year='2024-2025'
        )
        self.discipline = Discipline.objects.create(
            name='Алгоритмы',
            code='ASD-101',
            semester=1,
            academic_year='2024-2025'
        )
        self.discipline.groups.add(self.group)
        self.discipline.teachers.add(self.teacher)
        StudentGroup.objects.create(student=self.student, group=self.group)

        self.grade = GradeRecord.objects.create(
            student=self.student,
            discipline=self.discipline,
            teacher=self.teacher,
            grade=5,
            is_exam=True
        )

    def test_student_get_own_grades(self):
        """Test student getting own grades."""
        self.client.force_authenticate(user=self.student)
        response = self.client.get(reverse('api:grade-my-grades'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data), 0)

    def test_teacher_create_grade(self):
        """Test teacher creating a grade."""
        self.client.force_authenticate(user=self.teacher)
        data = {
            'student': self.student.id,
            'discipline': self.discipline.id,
            'grade': 4,
            'is_exam': False,
        }
        response = self.client.post(reverse('api:grade-list'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_student_cannot_create_grade(self):
        self.client.force_authenticate(user=self.student)
        response = self.client.post(reverse('api:grade-list'), {
            'student': self.student.id,
            'discipline': self.discipline.id,
            'grade': 4,
            'is_exam': False,
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
