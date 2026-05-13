"""
Django management command to generate test data for electronic_gradebook.

Usage: python manage.py generate_testdata
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import AcademicGroup, Discipline, StudentGroup, GradeRecord
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Generate test data for electronic_gradebook application'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🚀 Starting test data generation...'))

        # Create academic groups
        groups = []
        for i in range(1, 4):
            group, created = AcademicGroup.objects.get_or_create(
                code=f'BK{100 + i}',
                defaults={
                    'name': f'БК-{100 + i}',
                    'academic_year': '2024-2025',
                    'specialization': 'Программирование' if i == 1 else 'Инженерия' if i == 2 else 'Дизайн',
                    'description': f'Группа {i} курса'
                }
            )
            groups.append(group)
            status = '✓ Created' if created else '✗ Already exists'
            self.stdout.write(f'  {status}: Группа {group.name}')

        # Create teachers
        teachers = []
        teacher_data = [
            {'username': 'teacher1', 'email': 'teacher1@example.com', 'name': ('Иван', 'Преподавателев')},
            {'username': 'teacher2', 'email': 'teacher2@example.com', 'name': ('Мария', 'Учительская')},
            {'username': 'teacher3', 'email': 'teacher3@example.com', 'name': ('Петр', 'Лекторов')},
        ]

        for data in teacher_data:
            teacher, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'email': data['email'],
                    'role': 'teacher',
                    'first_name': data['name'][0],
                    'last_name': data['name'][1],
                    'is_staff': False,
                }
            )
            if created:
                teacher.set_password('12345678')
                teacher.save()
            teachers.append(teacher)
            status = '✓ Created' if created else '✗ Already exists'
            self.stdout.write(f'  {status}: Преподаватель {teacher.get_full_name()}')

        # Create students
        students = []
        student_names = [
            ('Алексей', 'Смирнов'), ('Борис', 'Иванов'), ('Виктор', 'Петров'),
            ('Дмитрий', 'Сидоров'), ('Елена', 'Морозова'), ('Виктория', 'Федорова'),
        ]

        for i, (first_name, last_name) in enumerate(student_names):
            student, created = User.objects.get_or_create(
                username=f'student{i+1}',
                defaults={
                    'email': f'student{i+1}@example.com',
                    'role': 'student',
                    'first_name': first_name,
                    'last_name': last_name,
                }
            )
            if created:
                student.set_password('12345678')
                student.save()
            students.append(student)
            status = '✓ Created' if created else '✗ Already exists'
            self.stdout.write(f'  {status}: Студент {student.get_full_name()}')

        # Add students to groups
        for i, student in enumerate(students):
            group = groups[i % len(groups)]
            sg, created = StudentGroup.objects.get_or_create(
                student=student,
                group=group,
                defaults={'is_active': True}
            )
            if created:
                self.stdout.write(f'  ✓ Добавлен {student.username} в группу {group.name}')

        # Create disciplines
        disciplines_data = [
            {'name': 'Алгоритмы и структуры данных', 'code': 'ASD-101', 'semester': 1, 'credits': 3},
            {'name': 'Веб-программирование', 'code': 'WEB-101', 'semester': 1, 'credits': 4},
            {'name': 'Базы данных', 'code': 'DB-101', 'semester': 2, 'credits': 3},
            {'name': 'Математический анализ', 'code': 'MA-101', 'semester': 1, 'credits': 4},
            {'name': 'Линейная алгебра', 'code': 'LA-101', 'semester': 1, 'credits': 3},
        ]

        disciplines = []
        for data in disciplines_data:
            discipline, created = Discipline.objects.get_or_create(
                code=data['code'],
                academic_year='2024-2025',
                defaults={
                    'name': data['name'],
                    'semester': data['semester'],
                    'hours': 36,
                    'credits': data['credits'],
                    'is_exam': True,
                    'is_credit': False,
                }
            )
            if created:
                # Add to all groups and random teachers
                discipline.groups.set(groups)
                discipline.teachers.set(random.sample(teachers, k=random.randint(1, 2)))
            disciplines.append(discipline)
            status = '✓ Created' if created else '✗ Already exists'
            self.stdout.write(f'  {status}: Дисциплина {discipline.name}')

        # Create grades
        grade_count = 0
        for student in students:
            try:
                student_group = StudentGroup.objects.get(student=student, is_active=True)
                group_disciplines = Discipline.objects.filter(groups=student_group.group)

                for discipline in group_disciplines:
                    # Create current grade
                    if random.random() > 0.3:  # 70% students have current grades
                        grade, created = GradeRecord.objects.get_or_create(
                            student=student,
                            discipline=discipline,
                            is_exam=False,
                            defaults={
                                'grade': random.choice([3, 4, 5]),
                                'teacher': discipline.teachers.first(),
                            }
                        )
                        if created:
                            grade_count += 1

                    # Create exam grade (only for some)
                    if random.random() > 0.5 and discipline.is_exam:
                        grade, created = GradeRecord.objects.get_or_create(
                            student=student,
                            discipline=discipline,
                            is_exam=True,
                            defaults={
                                'grade': random.choice([3, 4, 5]),
                                'teacher': discipline.teachers.first(),
                            }
                        )
                        if created:
                            grade_count += 1
            except StudentGroup.DoesNotExist:
                pass

        self.stdout.write(self.style.SUCCESS(f'\n✅ Test data generation completed!'))
        self.stdout.write(f'   - Групп: {len(groups)}')
        self.stdout.write(f'   - Преподавателей: {len(teachers)}')
        self.stdout.write(f'   - Студентов: {len(students)}')
        self.stdout.write(f'   - Дисциплин: {len(disciplines)}')
        self.stdout.write(f'   - Оценок: {grade_count}')
        self.stdout.write(f'\n📝 Тестовые аккаунты:')
        self.stdout.write(f'   Студент: student1 / 12345678')
        self.stdout.write(f'   Преподаватель: teacher1 / 12345678')
