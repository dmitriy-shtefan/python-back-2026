from rest_framework import status
from rest_framework.permissions import IsAuthenticated, BasePermission, SAFE_METHODS

from .functions import is_teacher
from .models import Course
from .serializers import CourseSerializer

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response


class IsTeacherOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or is_teacher(request.user)


@api_view(['GET', 'POST'])
@permission_classes([IsTeacherOrReadOnly])
def courses_list(request):
    if request.method == 'GET':
        courses = Course.objects.all()
        serializer = CourseSerializer(courses, many=True)
        return Response(serializer.data)

    serializer = CourseSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(teacher=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

