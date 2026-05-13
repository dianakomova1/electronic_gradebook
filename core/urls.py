"""
URL configuration for core application.
"""

from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),

    # Student URLs
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/grades/', views.student_grades, name='student_grades'),

    # Teacher URLs
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/grades/', views.teacher_grade_entry, name='teacher_grade_entry'),
    path('teacher/grades/<int:group_id>/', views.teacher_grade_entry, name='teacher_grade_entry_group'),
    path('teacher/add-grade/<int:student_id>/<int:discipline_id>/', views.add_grade, name='add_grade'),
]
