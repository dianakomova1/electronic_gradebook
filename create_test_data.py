#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gradebook.settings')
django.setup()

from django.contrib.auth import get_user_model
from core.models import AcademicGroup, Discipline, StudentGroup, GradeRecord

User = get_user_model()

# Create teacher
teacher = User.objects.create_user(
    username='teacher1',
    email='teacher@example.com',
    password='12345678',
    role='teacher',
    first_name='Иван',
    last_name='Преподавателев'
)
print(f"✓ Teacher created: {teacher.username}")

# Create student
student = User.objects.create_user(
    username='student1',
    email='student@example.com',
    password='12345678',
    role='student',
    first_name='Пётр',
    last_name='Студентов'
)
print(f"✓ Student created: {student.username}")

# Create academic group
group = AcademicGroup.objects.create(
    name='БК-101',
    code='BK101',
    academic_year='2024-2025',
    specialization='Программирование'
)
print(f"✓ Group created: {group.name}")

# Create discipline
discipline = Discipline.objects.create(
    name='Алгоритмы и структуры данных',
    code='ASD-101',
    semester=1,
    academic_year='2024-2025',
    hours=36,
    credits=3,
    is_exam=True
)
discipline.groups.add(group)
discipline.teachers.add(teacher)
print(f"✓ Discipline created: {discipline.name}")

# Add student to group
StudentGroup.objects.create(student=student, group=group)
print(f"✓ Student added to group")

# Add a grade record
GradeRecord.objects.create(
    student=student,
    discipline=discipline,
    teacher=teacher,
    grade=5,
    is_exam=False
)
print(f"✓ Grade record created")

print("\n✅ All test data created successfully!")
