from django.db import models
from django.contrib.auth.models import AbstractUser

# ======================================================
# Custom User Model (Admin / Member)
# Extends Django's AbstractUser
# ======================================================
class User(AbstractUser):
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    
    image = models.ImageField(upload_to='user_images/', null=True, blank=True)
    


# ======================================================
# Book Model
# ======================================================
class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    genre = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    added_date = models.DateField(auto_now_add=True)


# ======================================================
# Borrowing / Issue History
# ======================================================
class BorrowRecord(models.Model):
    member = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='borrower')
    book = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True, related_name='borrowed_book')
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)

    STATUS_CHOICES = (
        ('Issued', 'Issued'),
        ('Returned', 'Returned'),
        ('Overdue', 'Overdue'),
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Issued')




