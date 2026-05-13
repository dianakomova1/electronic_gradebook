"""
Custom permissions for API.
"""

from rest_framework import permissions


class IsStudent(permissions.BasePermission):
    """Permission to check if user is a student."""

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_student()


class IsTeacher(permissions.BasePermission):
    """Permission to check if user is a teacher."""

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_teacher()


class IsTeacherOrReadOnly(permissions.BasePermission):
    """Permission to allow teachers to write, others read-only."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_authenticated and request.user.is_teacher()


class IsOwnerOrTeacher(permissions.BasePermission):
    """Permission to allow students to view own grades, teachers to write."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return obj.student == request.user or request.user.is_teacher()
        return request.user and request.user.is_teacher()


class IsOwnProfileOrTeacher(permissions.BasePermission):
    """Permission to view own profile or be a teacher."""

    def has_object_permission(self, request, view, obj):
        return obj == request.user or request.user.is_teacher() or request.user.is_staff
