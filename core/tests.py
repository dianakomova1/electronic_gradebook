"""
Tests for core application.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import CustomUser, AcademicGroup, Discipline, GradeRecord, StudentGroup

User = get_user_model()


class CustomUserModelTest(TestCase):
    """Tests for CustomUser model."""

    def setUp(self):
        self.student = CustomUser.objects.create_user(
            username='student1',
            email='student@example.com',
            password='testpass123',
            role='student'
        )
        self.teacher = CustomUser.objects.create_user(
            username='teacher1',
            email='teacher@example.com',
            password='testpass123',
            role='teacher'
        )

    def test_create_student(self):
        self.assertTrue(self.student.is_student())
        self.assertFalse(self.student.is_teacher())

    def test_create_teacher(self):
        self.assertTrue(self.teacher.is_teacher())
        self.assertFalse(self.teacher.is_student())


class AcademicGroupModelTest(TestCase):
    """Tests for AcademicGroup model."""

    def setUp(self):
        self.group = AcademicGroup.objects.create(
            name='БК-101',
            code='BK101',
            academic_year='2024-2025',
            specialization='Программирование'
        )

    def test_create_group(self):
        self.assertEqual(str(self.group), 'БК-101 (2024-2025)')
        self.assertEqual(self.group.academic_year, '2024-2025')


class DisciplineModelTest(TestCase):
    """Tests for Discipline model."""

    def setUp(self):
        self.group = AcademicGroup.objects.create(
            name='БК-101',
            code='BK101',
            academic_year='2024-2025'
        )
        self.teacher = CustomUser.objects.create_user(
            username='teacher1',
            password='testpass123',
            role='teacher'
        )
        self.discipline = Discipline.objects.create(
            name='Алгоритмы и структуры данных',
            code='ASD-101',
            semester=1,
            academic_year='2024-2025',
            hours=36,
            credits=3,
            is_exam=True
        )
        self.discipline.groups.add(self.group)
        self.discipline.teachers.add(self.teacher)

    def test_create_discipline(self):
        self.assertEqual(str(self.discipline), 'Алгоритмы и структуры данных (ASD-101)')
        self.assertEqual(self.discipline.semester, 1)


class GradeRecordModelTest(TestCase):
    """Tests for GradeRecord model."""

    def setUp(self):
        self.student = CustomUser.objects.create_user(
            username='student1',
            password='testpass123',
            role='student'
        )
        self.teacher = CustomUser.objects.create_user(
            username='teacher1',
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

        self.grade_record = GradeRecord.objects.create(
            student=self.student,
            discipline=self.discipline,
            teacher=self.teacher,
            grade=5,
            is_exam=True
        )

    def test_create_grade(self):
        self.assertEqual(self.grade_record.grade, 5)
        self.assertTrue(self.grade_record.is_exam)
        self.assertEqual(self.grade_record.grade_percentage, 100.0)


class LoginViewTest(TestCase):
    """Tests for login view."""

    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='testuser',
            password='testpass123',
            role='student'
        )

    def test_login_page_loads(self):
        response = self.client.get(reverse('core:login'))
        self.assertEqual(response.status_code, 200)

    def test_valid_login(self):
        response = self.client.post(reverse('core:login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertRedirects(
            response,
            reverse('core:index'),
            fetch_redirect_response=False,
        )

    def test_invalid_login(self):
        response = self.client.post(reverse('core:login'), {
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)


class PublicRoleAssignmentTest(TestCase):
    """Public forms must never grant privileged roles."""

    def setUp(self):
        self.client = Client()
        self.group = AcademicGroup.objects.create(
            name='ИКБО-14-23',
            code='IKBO1423',
            academic_year='2025-2026',
        )

    def test_registration_always_creates_student(self):
        response = self.client.post(reverse('core:register'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'first_name': 'Диана',
            'last_name': 'Комова',
            'role': 'admin',
            'academic_group': self.group.pk,
            'password1': 'StrongPassword123!',
            'password2': 'StrongPassword123!',
        })

        self.assertRedirects(response, reverse('core:login'))
        user = CustomUser.objects.get(username='newuser')
        self.assertEqual(user.role, 'student')

    def test_profile_form_does_not_allow_role_change(self):
        user = CustomUser.objects.create_user(
            username='student',
            password='testpass123',
            role='student',
        )
        self.client.force_login(user)

        response = self.client.post(reverse('core:profile'), {
            'username': user.username,
            'email': 'student@example.com',
            'first_name': 'Диана',
            'last_name': 'Комова',
            'phone': '',
            'role': 'teacher',
        })

        self.assertRedirects(response, reverse('core:profile'))
        user.refresh_from_db()
        self.assertEqual(user.role, 'student')
