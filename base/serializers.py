from rest_framework import serializers
from .models import User, Book, BorrowRecord

# -------------------------
# User Serializer
# -------------------------
class UserSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(required=False, allow_null=True, use_url=True)
    class Meta:
        model = User
        
        fields = ['id', 'username', 'email', 'password','image']
        extra_kwargs = {
            'password': {'write_only': True},
             # optional
        }

    def validate_image(self, value):
        # Treat empty string as None
        if value == "":
            return None
        return value
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

# -------------------------
# Book Serializer
# -------------------------
class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'genre', 'description', 'quantity', 'added_date']
        


# -------------------------
# Borrow Record Serializer
# -------------------------
class BorrowRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = BorrowRecord
        fields = ['id', 'member', 'book', 'issue_date', 'due_date', 'return_date', 'status']
