from django.contrib import admin
from django.urls import path
from base.views import register_view, login_view, logout_view, home_view,borrow_list_view, user_list_view, user_borrow_list_view, return_book_view, add_book_view,admin_user_detail_view, borrow_book_for_user_view,borrow_book_view
from base.Api_views import UserViewSet, LoginViewSet, BookViewSet, BorrowRecordViewSet


# User endpoints
user_list = UserViewSet.as_view({
    'get': 'list',
    'post': 'create'
})
user_detail = UserViewSet.as_view({
    'get': 'retrieve',
    'put': 'update',
    'patch': 'update',
    'delete': 'destroy'
})

# Book endpoints
book_list = BookViewSet.as_view({
    'get': 'list',
    'post': 'create'
})
book_detail = BookViewSet.as_view({
    'get': 'retrieve',
    'put': 'update',
    'patch': 'update',
    'delete': 'destroy'
})

# BorrowRecord endpoints
borrow_list = BorrowRecordViewSet.as_view({
    'get': 'list',
    'post': 'create'
})
borrow_detail = BorrowRecordViewSet.as_view({
    'get': 'retrieve',
    'put': 'update',
    'patch': 'update',
    'delete': 'destroy'
})

# Login endpoint
api_login_view = LoginViewSet.as_view({'post': 'create'})



urlpatterns = [
    path('admin/', admin.site.urls),

    # ----------------------------
    # Auth
    # ----------------------------
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    # ----------------------------
    # Books
    # ----------------------------
    path('home/', home_view, name='home'),
    path('book/add/', add_book_view, name='add_book'),

    # ----------------------------
    # User Borrow History (Own)
    # ----------------------------
    path('borrow/list/', borrow_list_view, name='borrow_list'),

    # ----------------------------
    # Admin: List of Users (for borrow/return actions)
    # ----------------------------
    path('users/', user_list_view, name='user_list'),

    # Borrow book for a user from book list
    path('borrow/<int:book_id>/<int:user_id>/', borrow_book_view, name='borrow_book'),

    # Return book for any user
    path('return/<int:record_id>/', return_book_view, name='return_book'),

    # ----------------------------
    # Admin: All Users Borrow Records (search/filter)
    # ----------------------------
    path('borrow-records/', user_borrow_list_view, name='user_borrow_list'),

    # ----------------------------
    # Admin: Borrow Book for User from User Detail Page
    # ----------------------------
    path('a/users/<int:user_id>/borrow/', borrow_book_for_user_view, name='borrow_book_for_user'),

    # ----------------------------
    # Admin: User Detail Page
    # ----------------------------
    path('a/users/<int:user_id>/', admin_user_detail_view, name='admin_user_detail'),

      # Users
    path('api/users/', user_list, name='api-users-list'),
    path('api/users/<int:pk>/', user_detail, name='api-users-detail'),

    # Books
    path('api/books/', book_list, name='api-books-list'),
    path('api/books/<int:pk>/', book_detail, name='api-books-detail'),

    # Borrow Records
    path('api/borrow-records/', borrow_list, name='api-borrow-list'),
    path('api/borrow-records/<int:pk>/', borrow_detail, name='api-borrow-detail'),

    # Login
    path('api/login/', api_login_view, name='api-login'),

]
