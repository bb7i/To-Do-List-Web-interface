from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Task, Category, UserActivityLog
from .serializers import TaskSerializer, CategorySerializer
import tablib
from django.http import HttpResponse
from .pdf import render_tasks_pdf
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.authentication import JWTAuthentication
from .signals import log_user_activity


class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return getattr(obj, 'user_id', None) == request.user.id


class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = (permissions.IsAuthenticated, IsOwner)
    filter_backends = (DjangoFilterBackend, filters.OrderingFilter)
    filterset_fields = {
        'is_completed': ['exact'],
        'category': ['exact', 'isnull'],
        'priority': ['exact', 'gte', 'lte'],
    }
    ordering_fields = ('created_at', 'priority')

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def toggle(self, request, pk=None):
        task = self.get_object()
        task.is_completed = not task.is_completed
        task.save(update_fields=['is_completed', 'updated_at'])
        
        # Log toggle activity
        log_user_activity(
            request.user, 
            UserActivityLog.Action.TASK_TOGGLED,
            f"Toggled task '{task.title}' to {'completed' if task.is_completed else 'active'}",
            request
        )
        
        return Response(self.get_serializer(task).data)

    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def export_csv(self, request):
        user = request.user if request.user and request.user.is_authenticated else None
        if user is None:
            token = request.query_params.get('token')
            if token:
                authenticator = JWTAuthentication()
                try:
                    validated = authenticator.get_validated_token(token)
                    user = authenticator.get_user(validated)
                except Exception:
                    pass
        if user is None:
            return Response({'detail': 'Authentication credentials were not provided.'}, status=401)
        queryset = self.filter_queryset(Task.objects.filter(user=user))
        data = tablib.Dataset(headers=["id", "title", "description", "is_completed", "priority", "category", "created_at", "updated_at"]) 
        for t in queryset.select_related('category'):
            data.append([
                t.id,
                t.title,
                t.description,
                t.is_completed,
                t.priority,
                t.category.name if t.category else '',
                t.created_at.isoformat(),
                t.updated_at.isoformat(),
            ])
        response = HttpResponse(data.export('csv'), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="tasks.csv"'
        
        # Log export activity
        log_user_activity(
            user, 
            UserActivityLog.Action.EXPORT_CSV,
            f"Exported {queryset.count()} tasks to CSV",
            request
        )
        
        return response

    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def export_pdf(self, request):
        user = request.user if request.user and request.user.is_authenticated else None
        if user is None:
            token = request.query_params.get('token')
            if token:
                authenticator = JWTAuthentication()
                try:
                    validated = authenticator.get_validated_token(token)
                    user = authenticator.get_user(validated)
                except Exception:
                    pass
        if user is None:
            return Response({'detail': 'Authentication credentials were not provided.'}, status=401)
        queryset = self.filter_queryset(Task.objects.filter(user=user))
        pdf_bytes = render_tasks_pdf(queryset)
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="tasks.pdf"'
        
        # Log export activity
        log_user_activity(
            user, 
            UserActivityLog.Action.EXPORT_PDF,
            f"Exported {queryset.count()} tasks to PDF",
            request
        )
        
        return response

# Create your views here.
