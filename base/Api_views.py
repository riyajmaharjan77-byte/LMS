from rest_framework.viewsets import ModelViewSet, GenericViewSet
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny

from django.contrib.auth import authenticate

from .models import User, Book, BorrowRecord
from .serializers import UserSerializer, BookSerializer, BorrowRecordSerializer


class UserViewSet(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]  # anyone can register

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)  # <-- pass modified data
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "User registered successfully"},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class LoginViewSet(GenericViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def create(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(username=username, password=password)

        if user:
            return Response({"message": "Login successful"}, status=status.HTTP_200_OK)

        return Response(
            {"error": "Invalid username or password"},
            status=status.HTTP_401_UNAUTHORIZED
        )

class BookViewSet(ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticated]   # only logged-in users can access

class BorrowRecordViewSet(GenericViewSet):
    queryset = BorrowRecord.objects.all()
    serializer_class = BorrowRecordSerializer
    permission_classes = [IsAuthenticated]

    # LIST (User Borrow History)
    def list(self, request):
        records = BorrowRecord.objects.filter(member=request.user)
        serializer = self.get_serializer(records, many=True)
        return Response(serializer.data)

    # CREATE (Borrow a Book)
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save(member=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # RETRIEVE ONE RECORD
    def retrieve(self, request, pk=None):
        record = self.get_queryset().get(pk=pk)
        serializer = self.get_serializer(record)
        return Response(serializer.data)

    # UPDATE (Return Book)
    def update(self, request, pk=None):
        record = self.get_queryset().get(pk=pk)
        serializer = self.get_serializer(record, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE RECORD
    def destroy(self, request, pk=None):
        record = self.get_queryset().get(pk=pk)
        record.delete()
        return Response({"message": "Record deleted successfully"})

