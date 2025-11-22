from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Book, BorrowRecord

# Register Book and BorrowRecord normally
admin.site.register(Book)
admin.site.register(BorrowRecord)

# Register User with custom admin
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('image',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Extra Info', {'fields': ('image',)}),
    )
