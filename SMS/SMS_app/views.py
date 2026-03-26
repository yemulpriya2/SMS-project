from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from SMS_app.models import Student

# Create your views here.
def login_view(request):
    if request.user.is_authenticated:
        return redirect("/Student/home/")
    
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'✓ Welcome back, {user.username}! Login successful!')
            return redirect("/Student/home/")
        else:
            messages.error(request, "❌ Invalid username or password!")
            return render(request, "login.html")
    
    return render(request, "login.html")

def signup_view(request):
    if request.user.is_authenticated:
        return redirect("/Student/")
    
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        
        # Validation
        errors = []
        
        if not username or not email or not password or not confirm_password:
            errors.append("All fields are required")
        
        if len(username) < 3:
            errors.append("Username must be at least 3 characters long")
        
        if len(password) < 6:
            errors.append("Password must be at least 6 characters long")
        
        if password != confirm_password:
            errors.append("Passwords do not match")
        
        if User.objects.filter(username=username).exists():
            errors.append("Username already exists")
        
        if User.objects.filter(email=email).exists():
            errors.append("Email already registered")
        
        if errors:
            context = {"errors": errors}
            return render(request, "signup.html", context)
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        user.save()
        
        # Login and redirect
        login(request, user)
        messages.success(request, f'✓ Account created! Welcome {first_name}, you are logged in!')
        return redirect("/Student/home/")
    
    return render(request, "signup.html")

def logout_view(request):
    logout(request)
    return redirect("/Student/login/")




def home_view(request):
    return render(request,"home.html")



def get_All_student(request):
    db = Student.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '').strip()
    filter_subject = request.GET.get('subject', '').strip()
    
    if search_query:
        db = db.filter(Q(s_name__icontains=search_query) | 
                       Q(roll__icontains=search_query) |
                       Q(subject__icontains=search_query))
    
    if filter_subject:
        db = db.filter(subject__iexact=filter_subject)
    
    # Get all subjects for filter dropdown
    all_subjects = Student.objects.values_list('subject', flat=True).distinct()
    
    context = {
        "data": db,
        "search_query": search_query,
        "filter_subject": filter_subject,
        "subjects": all_subjects
    }
    return render(request, "display.html", context)


def _require_authenticated(request, action_verb: str):
    if request.user.is_authenticated:
        return None
    messages.error(request, f"Please login to {action_verb} a student.")
    return redirect("/Student/login/")

def insert_student(request):
    auth_redirect = _require_authenticated(request, "add")
    if auth_redirect:
        return auth_redirect

    if request.method=="POST":
        try:
            roll = int(request.POST.get("roll_no"))
        except (TypeError, ValueError):
            messages.error(request, "Please enter a valid roll number.")
            return render(request, "insert.html")
        s_name=request.POST.get("sname")
        subject=request.POST.get("sub")
        try:
            marks = float(request.POST.get("mk"))
        except (TypeError, ValueError):
            messages.error(request, "Please enter valid marks.")
            return render(request, "insert.html")
        photo=request.FILES.get("photo")

        obj=Student(roll=roll,s_name=s_name,subject=subject,marks=marks,photo=photo)
        obj.save()
        
        messages.success(request, f'✓ Student "{s_name}" added successfully!')

        return redirect("/Student/Student/")
    
    return render(request,"insert.html")


def update_student(request,pk):
    auth_redirect = _require_authenticated(request, "update")
    if auth_redirect:
        return auth_redirect

    try:
        obj = Student.objects.get(pk=pk)
    except Student.DoesNotExist:
        messages.error(request, "Student not found. Please select a valid student to update.")
        return redirect("/Student/Student/")

    if request.method=="POST":
        s_name=request.POST.get("sname")
        subject=request.POST.get("sub")
        try:
            marks = float(request.POST.get("mk"))
        except (TypeError, ValueError):
            messages.error(request, "Please enter valid marks.")
            context={"data":obj}
            return render(request, "update.html", context)
        photo=request.FILES.get("photo")

        obj.s_name=s_name
        obj.subject=subject
        obj.marks=marks
        if photo:
            obj.photo=photo
        obj.save()
        
        messages.success(request, f'✓ Student "{s_name}" updated successfully!')

        return redirect("/Student/Student/")
    
    context={"data":obj}

    return render(request,"update.html",context)


def delete_student(request,pk):
    auth_redirect = _require_authenticated(request, "delete")
    if auth_redirect:
        return auth_redirect

    try:
        obj = Student.objects.get(pk=pk)
    except Student.DoesNotExist:
        messages.error(request, "Student not found. Please select a valid student to delete.")
        return redirect("/Student/Student/")

    if request.method=="POST":
        student_name = obj.s_name
        obj.delete()
        
        messages.success(request, f'✓ Student "{student_name}" deleted successfully!')

        return redirect("/Student/Student/")
    context={"data":obj}
    return render(request,"deletestudent.html",context)


def update_student_no_pk(request):
    auth_redirect = _require_authenticated(request, "update")
    if auth_redirect:
        return auth_redirect
    messages.info(request, "Please select a student to update from All Students.")
    return redirect("/Student/Student/")


def delete_student_no_pk(request):
    auth_redirect = _require_authenticated(request, "delete")
    if auth_redirect:
        return auth_redirect
    messages.info(request, "Please select a student to delete from All Students.")
    return redirect("/Student/Student/")
