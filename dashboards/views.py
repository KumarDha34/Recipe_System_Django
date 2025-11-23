from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.db import models
from accounts.forms import AdminPasswordChangeForm,AdminProfileForm
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
import json
from accounts.models import CustomUser
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages

# helper decorator to restrict dashboards
def role_required(allowed_roles):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.role not in allowed_roles:
                return HttpResponseForbidden("You are not allowed to access this page")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


@login_required
@role_required(["admin"])
def admin_dashboard(request):
    # 📊 Basic Statistics
    total_recipes = Recipe.objects.count()
    total_users = CustomUser.objects.exclude(role="admin").count()
    pending_reviews = Recipe.objects.filter(status="Pending").count()

    # Active users (optional: those who logged in recently)
    recent_days = timezone.now() - timedelta(days=30)
    active_users = CustomUser.objects.filter(last_login__gte=recent_days).count()

    # 📈 Chart Data: Recipes Uploaded (Last 30 days)
    recipe_chart_labels = []
    recipe_chart_data = []
    today = timezone.now().date()
    for i in range(30):
        day = today - timedelta(days=i)
        count = Recipe.objects.filter(created_at__date=day).count()
        recipe_chart_labels.append(day.strftime("%b %d"))
        recipe_chart_data.append(count)

    recipe_chart_labels.reverse()
    recipe_chart_data.reverse()

    # 📊 Chart Data: User Signups (Last 30 days)
    user_chart_labels = []
    user_chart_data = []
    for i in range(30):
        day = today - timedelta(days=i)
        count = CustomUser.objects.filter(date_joined__date=day).count()
        user_chart_labels.append(day.strftime("%b %d"))
        user_chart_data.append(count)

    user_chart_labels.reverse()
    user_chart_data.reverse()

    # 📜 Recent Recipes
    recent_recipes = Recipe.objects.select_related("contributor", "category").order_by("-created_at")[:5]

    # 👥 Recent Users
    recent_users = CustomUser.objects.exclude(role="admin").order_by("-date_joined")[:5]

    context = {
        "total_recipes": total_recipes,
        "active_users": active_users,
        "pending_reviews": pending_reviews,
        "total_users": total_users,
        "recent_recipes": recent_recipes,
        "recent_users": recent_users,
        "recipe_chart_labels": json.dumps(recipe_chart_labels),
        "recipe_chart_data": json.dumps(recipe_chart_data),
        "user_chart_labels": json.dumps(user_chart_labels),
        "user_chart_data": json.dumps(user_chart_data),
    }

    return render(request, "admin_dashboard.html", context)

@role_required(['contributors'])
@login_required
def contributor_dashboard(request):
    recipes = Recipe.objects.filter(contributor=request.user)
    total_recipes = recipes.count()
    approved_count = recipes.filter(status="approved").count()
    pending_count = recipes.filter(status="pending").count()
    rejected_count = recipes.filter(status="rejected").count()
    average_rating = recipes.aggregate(avg=models.Avg('reviews__rating'))['avg'] or 0
    total_comments = recipes.aggregate(total=models.Count('reviews'))['total']

    recent_recipes = recipes.order_by('-created_at')[:5]
    recent_reviews = Review.objects.filter(recipe__contributor=request.user).select_related('recipe', 'user')[:5]

    context = {
        "total_recipes": total_recipes,
        "approved_count": approved_count,
        "pending_count": pending_count,
        "rejected_count": rejected_count,
        "average_rating": round(average_rating, 1),
        "total_comments": total_comments,
        "recent_recipes": recent_recipes,
        "recent_reviews": recent_reviews,
    }
    return render(request, "contributor_dashboard.html", context)

from recipes.models import Recipe, Review

@login_required
@role_required(["user"])
def user_dashboard(request):
    user = request.user

    # ✅ Stats
    total_favorites = user.favorite_recipes.filter(status="approved").count()
    total_reviews = Review.objects.filter(user=user).count()

    # ✅ Show a few recently reviewed or favorited recipes
    recent_reviews = Review.objects.filter(user=user).select_related("recipe").order_by("-created_at")[:3]
    recent_favorites = user.favorite_recipes.filter(status="approved").order_by("-created_at")[:3]

    # ✅ Trending / Recommended
    trending = Recipe.objects.filter(status="approved", is_featured=True).order_by("-views")[:4]

    context = {
        "total_favorites": total_favorites,
        "total_reviews": total_reviews,
        "recent_reviews": recent_reviews,
        "recent_favorites": recent_favorites,
        "trending": trending,
    }
    return render(request, "user_dashboard.html", context)


@login_required
@role_required(['admin'])
def admin_settings(request):
    if request.method == "POST":
        if 'update_profile' in request.POST:
            profile_form = AdminProfileForm(request.POST, request.FILES, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, "Profile updated successfully.")
                return redirect('admin_settings')
        elif 'change_password' in request.POST:
            password_form = AdminPasswordChangeForm(request.user, request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password changed successfully.")
                return redirect('admin_settings')
    else:
        profile_form = AdminProfileForm(instance=request.user)
        password_form = AdminPasswordChangeForm(request.user)

    return render(request, 'accounts/admin_settings.html', {
        'profile_form': profile_form,
        'password_form': password_form
    })