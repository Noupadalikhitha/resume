from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.activity import ActivityLog
from jobs.models import Job
from jobs.serializers import JobSerializer


class JobListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        archived = request.query_params.get('archived', 'false').lower() == 'true'
        search = request.query_params.get('search', '')
        queryset = Job.objects(is_archived=archived)
        if search:
            queryset = queryset.filter(title__icontains=search)
        jobs = queryset.order_by('-created_at')
        serializer = JobSerializer(jobs, many=True)
        return Response({'success': True, 'results': serializer.data, 'count': len(serializer.data)})

    def post(self, request):
        serializer = JobSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        job = serializer.save()
        ActivityLog(
            user_id=str(request.user.id),
            action='create_job',
            resource_type='job',
            resource_id=str(job.id),
        ).save()
        return Response({'success': True, 'job': JobSerializer(job).data},
                        status=status.HTTP_201_CREATED)


class JobDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, job_id):
        return Job.objects.get(id=job_id)

    def get(self, request, job_id):
        try:
            job = self.get_object(job_id)
        except Job.DoesNotExist:
            return Response({'success': False, 'error': 'Job not found'},
                            status=status.HTTP_404_NOT_FOUND)
        return Response({'success': True, 'job': JobSerializer(job).data})

    def put(self, request, job_id):
        try:
            job = self.get_object(job_id)
        except Job.DoesNotExist:
            return Response({'success': False, 'error': 'Job not found'},
                            status=status.HTTP_404_NOT_FOUND)
        serializer = JobSerializer(job, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        job = serializer.save()
        return Response({'success': True, 'job': JobSerializer(job).data})

    def delete(self, request, job_id):
        try:
            job = self.get_object(job_id)
        except Job.DoesNotExist:
            return Response({'success': False, 'error': 'Job not found'},
                            status=status.HTTP_404_NOT_FOUND)
        job.delete()
        return Response({'success': True, 'message': 'Job deleted'})


class JobArchiveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response({'success': False, 'error': 'Job not found'},
                            status=status.HTTP_404_NOT_FOUND)
        job.is_archived = not job.is_archived
        job.is_active = not job.is_archived
        job.save()
        return Response({
            'success': True,
            'message': 'Job archived' if job.is_archived else 'Job restored',
            'job': JobSerializer(job).data,
        })
