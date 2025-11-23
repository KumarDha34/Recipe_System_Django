from django.shortcuts import render,redirect,get_object_or_404
from .models import CustomUser
from .forms import UserSignupForm,LoginForm
from django.contrib import messages
from django.contrib.auth import login,logout,authenticate
from django.contrib.auth.decorators import login_required
from dashboards.views import role_required
from django.db.models import Count, Q

def landing(request):
    return render(request,'landing.html')
#------------------ SIGNUP ----------------
def signup_view(request):
    if request.method=="POST":
        form=UserSignupForm(request.POST)
        if form.is_valid():
            user=form.save(commit=False)
            if user.role=="admin":
                messages.error(request,"You cannot signup as admin")
                return redirect("signup")
            user.save()
            messages.success(request,"Signup Successfully please login ")
            return redirect('login')
    else:
        form=UserSignupForm()
    return render(request,'accounts/signup.html',{'form':form})


# -------------------- LOGIN ------------
def login_view(request):
    if request.method=="POST":
        form=LoginForm(request,data=request.POST)
        if form.is_valid():
            username=form.cleaned_data.get('username')
            password=form.cleaned_data.get('password')
            user=authenticate(username=username,password=password)
            if user is not None:
                login(request,user)
                messages.success(request,f'Welcome {user.username}')
            # ----------Role Based Redirection
            if user.role=='admin':
                return redirect('admin_dashboard')
            elif user.role=='contributors':
                return redirect('contributor_dashboard')
            else:
                return redirect('user_dashboard')
        else:
            messages.error(request,"Invalid Credentials")
    else:
        form=LoginForm()
    return render(request,'accounts/login.html',{'form':form})

# ----------------------- LOGOUT ---------------------
def logout_view(request):
    logout(request)
    messages.success(request,'You have been logout successfully')
    return redirect('login')


# ------------------------User (Contributor and Customer Management)
@login_required
@role_required(['admin'])
def user_list(request):
    # Fetch all users except admin
    users = CustomUser.objects.exclude(role="admin").order_by('-date_joined')

    # Summary metrics for dashboard cards
    total_users = users.count()
    active_users = users.filter(is_active=True).count()
    inactive_users = users.filter(is_active=False).count()
    contributor_count = users.filter(role='contributors').count()

    # Optional: search functionality (server-side)
    query = request.GET.get('q')
    if query:
        users = users.filter(
            Q(username__icontains=query) | Q(email__icontains=query)
        )

    context = {
        "users": users,
        "total_users": total_users,
        "active_users": active_users,
        "inactive_users": inactive_users,
        "contributor_count": contributor_count,
    }

    return render(request, "accounts/user_list.html", context)

@login_required
@role_required(['admin'])
def approve_contributor(request,user_id):
    user=get_object_or_404(CustomUser,id=user_id,role="contributors")
    user.is_active=True
    user.save()
    messages.success(request,f"{user.username} has been approved as a contributors")
    return redirect("user_list")

@login_required
@role_required(['admin'])
def reject_contributor(request,user_id):
    user=get_object_or_404(CustomUser,id=user_id,role="contributors")
    user.is_active=True
    user.save()
    messages.warning(request,f"{user.username} has been rejected as a contributors")
    return redirect("user_list")

@login_required
@role_required(['admin'])
def delete_user(request,user_id):
    user=get_object_or_404(CustomUser,id=user_id)
    user.delete()
    messages.success(request,"User deleted Successfully")
    return redirect("user_list")
