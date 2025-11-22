from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.core.paginator import Paginator
from django.db.models import Q
from .models import User, Book, BorrowRecord

# ----------------------------
# REGISTER USER
# ----------------------------
def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        email = request.POST.get("email")
        image = request.FILES.get("image")
        error_message = ""

        if not username: error_message += "Username required. "
        if not password: error_message += "Password required. "
        if not email: error_message += "Email required. "

        if User.objects.filter(username=username).exists():
            error_message += "Username already exists. "
        if '@' not in email or '.com' not in email.split('@')[-1]:
            error_message += "Invalid email. "

        if not error_message:
            User.objects.create(
                username=username,
                email=email,
                password=make_password(password),
                image=image
            )
            return render(request, "register.html", {"success": "Registered successfully!"})

        return render(request, "register.html", {"error": error_message})

    return render(request, "register.html")


# ----------------------------
# LOGIN / LOGOUT
# ----------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        error_message = ""

        if not username: error_message += "Username required. "
        if not password: error_message += "Password required. "

        user = authenticate(username=username, password=password)
        if user is None and not error_message:
            error_message = "Invalid credentials!"

        if not error_message:
            login(request, user)
            return redirect("home")

        return render(request, "login.html", {"error": error_message})

    return render(request, "login.html")


@login_required(login_url='login')
def logout_view(request):
    logout(request)
    return redirect('login')


# ----------------------------
# HOME (BOOK LIST FOR ALL USERS)
# ----------------------------
@login_required(login_url="login")
def home_view(request):
    books = Book.objects.all()
    search = request.GET.get("search")

    if search:
        books = books.filter(
            Q(title__icontains=search) |
            Q(author__icontains=search) |
            Q(genre__icontains=search)
        )

    paginator = Paginator(books, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "home.html", {
        "books": books,
        "page_obj": page_obj,
        "search": search,
    })


# ----------------------------
# USER BORROW LIST (OWN HISTORY)
# ----------------------------
@login_required(login_url="login")
def borrow_list_view(request):
    records = BorrowRecord.objects.filter(member=request.user).order_by("-issue_date")
    paginator = Paginator(records, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "borrowlist.html", {
        "records": records,
        "page_obj": page_obj,
    })


# ----------------------------
# ADMIN: LIST OF USERS (FOR BORROW/RETURN)
# ----------------------------
@login_required(login_url="login")
def user_list_view(request):
    if not request.user.is_superuser:
        return redirect("home")

    users = User.objects.filter(is_superuser=False)
    search = request.GET.get("search")
    if search:
        users = users.filter(username__icontains=search)

    paginator = Paginator(users, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "userlist.html", {
        "users": users,
        "page_obj": page_obj,
        "search": search
    })


# ----------------------------
# ADMIN: ALL USERS BORROW RECORDS (SEARCH/FILTER)
# ----------------------------
@login_required(login_url="login")
def user_borrow_list_view(request):
    if not request.user.is_superuser:
        return redirect("home")

    records = BorrowRecord.objects.select_related("member", "book").order_by("-issue_date")
    member_search = request.GET.get("member")
    due_date_filter = request.GET.get("due_date")

    if member_search:
        records = records.filter(member__username__icontains=member_search)
    if due_date_filter:
        records = records.filter(due_date=due_date_filter)

    paginator = Paginator(records, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "userborrowlist.html", {
        "borrow_records": records,
        "page_obj": page_obj,
        "member_search": member_search or "",
        "due_date_filter": due_date_filter or ""
    })


# ----------------------------
# ADMIN: RETURN BOOK FOR ANY USER
# ----------------------------
@login_required(login_url="login")
def return_book_view(request, record_id):
    if not request.user.is_superuser:
        return redirect("home")

    try:
        record = BorrowRecord.objects.get(id=record_id)
    except BorrowRecord.DoesNotExist:
        return redirect("user_list")

    if request.method == "POST":
        record.status = "Returned"
        record.return_date = request.POST.get("return_date") or None
        record.save()

        book = record.book
        book.quantity += 1
        book.save()
        return redirect("admin_user_detail", user_id=record.member.id)

    return render(request, "returnbook.html", {"record": record})


# ----------------------------
# ADMIN: ADD BOOK
# ----------------------------
@login_required(login_url="login")
def add_book_view(request):
    if not request.user.is_superuser:
        return redirect("home")

    if request.method == "POST":
        title = request.POST.get("title")
        author = request.POST.get("author")
        genre = request.POST.get("genre")
        quantity = int(request.POST.get("quantity") or 0)

        Book.objects.create(title=title, author=author, genre=genre, quantity=quantity)
        return render(request, "addbook.html", {"success": "Book added successfully!"})

    return render(request, "addbook.html")


# ----------------------------
# ADMIN: USER DETAIL WITH BORROW RECORDS AND AVAILABLE BOOKS
# ----------------------------
@login_required(login_url='login')
def admin_user_detail_view(request, user_id):
    if not request.user.is_superuser:
        return redirect("home")

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return redirect("user_list")

    borrow_records = BorrowRecord.objects.filter(member=user)
    available_books = Book.objects.filter(quantity__gt=0)

    return render(request, "userdetail.html", {
        "user_obj": user,
        "borrow_records": borrow_records,
        "available_books": available_books
    })


# ----------------------------
# ADMIN: BORROW BOOK FOR USER FROM USER DETAIL PAGE
# ----------------------------
@login_required(login_url='login')
def borrow_book_for_user_view(request, user_id):
    if not request.user.is_superuser:
        return redirect("home")

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return redirect("user_list")

    if request.method == "POST":
        book_id = request.POST.get("book_id")
        due_date = request.POST.get("due_date")

        if not book_id or not due_date:
            return redirect("admin_user_detail", user_id=user.id)

        try:
            book = Book.objects.get(id=book_id)
        except Book.DoesNotExist:
            return redirect("admin_user_detail", user_id=user.id)

        if book.quantity > 0:
            BorrowRecord.objects.create(member=user, book=book, due_date=due_date, status="Issued")
            book.quantity -= 1
            book.save()

        return redirect("admin_user_detail", user_id=user.id)

    return redirect("admin_user_detail", user_id=user.id)


# ----------------------------
# ADMIN: BORROW BOOK FOR ANY USER (FROM BOOK LIST PAGE)
# ----------------------------
@login_required(login_url='login')
def borrow_book_view(request, book_id, user_id):
    if not request.user.is_superuser:
        return redirect("home")

    try:
        user = User.objects.get(id=user_id)
        book = Book.objects.get(id=book_id)
    except (User.DoesNotExist, Book.DoesNotExist):
        return redirect("user_list")

    # Check if the user already has this book issued
    if BorrowRecord.objects.filter(member=user, book=book, status="Issued").exists():
        return redirect("user_list")

    if request.method == "POST":
        due_date = request.POST.get("due_date")
        if due_date and book.quantity > 0:
            BorrowRecord.objects.create(member=user, book=book, due_date=due_date, status="Issued")
            book.quantity -= 1
            book.save()
        return redirect("user_list")

    # Render a page to select due date
    return render(request, "borrowbook.html", {
        "member": user,
        "book": book
    })
