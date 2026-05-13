"""
URL configuration for API endpoints.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    UserViewSet, AcademicGroupViewSet, StudentGroupViewSet,
    DisciplineViewSet, GradeRecordViewSet
)

app_name = 'api'

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'groups', AcademicGroupViewSet, basename='group')
router.register(r'student-groups', StudentGroupViewSet, basename='student-group')
router.register(r'disciplines', DisciplineViewSet, basename='discipline')
router.register(r'grades', GradeRecordViewSet, basename='grade')

urlpatterns = [
    path('', include(router.urls)),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
