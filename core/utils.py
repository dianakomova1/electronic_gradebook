"""
Utility functions for core application.
"""

from django.db.models import Avg, Count, Q
from decimal import Decimal

from .models import GradeRecord, StudentGroup, Discipline


def calculate_average_grade(student, discipline=None, is_exam=None):
    """
    Calculate average grade for a student.

    Args:
        student: CustomUser instance
        discipline: Optional Discipline instance to calculate average for specific discipline
        is_exam: Optional bool to filter exam/current grades

    Returns:
        Decimal: Average grade or 0 if no grades found
    """
    query = GradeRecord.objects.filter(student=student, grade__gt=0)

    if discipline:
        query = query.filter(discipline=discipline)

    if is_exam is not None:
        query = query.filter(is_exam=is_exam)

    avg = query.aggregate(Avg('grade'))['grade__avg']
    return Decimal(avg) if avg else Decimal('0.00')


def get_student_grades_by_semester(student):
    """
    Get all grades for a student grouped by semester.

    Returns:
        dict: {semester_number: [(discipline, grade, is_exam), ...]}
    """
    grades_by_semester = {}

    disciplines = Discipline.objects.filter(
        groups__students__student=student,
        groups__students__is_active=True
    ).distinct()

    for semester in range(1, 9):
        semester_disciplines = disciplines.filter(semester=semester)
        semester_data = []

        for discipline in semester_disciplines:
            try:
                grade = GradeRecord.objects.get(student=student, discipline=discipline)
                semester_data.append({
                    'discipline': discipline,
                    'grade': grade,
                    'is_exam': grade.is_exam,
                })
            except GradeRecord.DoesNotExist:
                semester_data.append({
                    'discipline': discipline,
                    'grade': None,
                    'is_exam': None,
                })

        if semester_data:
            grades_by_semester[semester] = semester_data

    return grades_by_semester


def get_academic_status(average_grade):
    """
    Get academic status based on average grade.

    Returns:
        str: Status label
    """
    if average_grade >= Decimal('4.5'):
        return 'Отличник'
    elif average_grade >= Decimal('4.0'):
        return 'Хорошист'
    elif average_grade >= Decimal('3.0'):
        return 'Успевающий'
    elif average_grade >= Decimal('2.0'):
        return 'Неуспевающий'
    else:
        return 'Критическое состояние'


def get_teacher_statistics(teacher):
    """
    Get statistics for a teacher.

    Returns:
        dict: Statistics dictionary
    """
    disciplines = teacher.disciplines_taught.all()
    grades_given = GradeRecord.objects.filter(teacher=teacher)

    return {
        'total_disciplines': disciplines.count(),
        'total_grades_given': grades_given.count(),
        'average_grade_given': grades_given.aggregate(Avg('grade'))['grade__avg'] or 0,
        'students_taught': grades_given.values('student').distinct().count(),
    }


def get_group_statistics(group):
    """
    Get statistics for an academic group.

    Returns:
        dict: Statistics dictionary
    """
    active_students = StudentGroup.objects.filter(group=group, is_active=True)

    return {
        'total_students': active_students.count(),
        'total_grades_recorded': GradeRecord.objects.filter(
            student__student_groups__group=group
        ).count(),
        'average_group_grade': GradeRecord.objects.filter(
            student__student_groups__group=group,
            grade__gt=0
        ).aggregate(Avg('grade'))['grade__avg'] or 0,
    }
