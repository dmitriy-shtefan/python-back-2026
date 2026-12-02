from .models import Course
from .serializers import CourseSerializer

from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(['GET'])
def courses_list(request):
    courses = Course.objects.all()
    serializer = CourseSerializer(courses, many=True)
    return Response(serializer.data)
