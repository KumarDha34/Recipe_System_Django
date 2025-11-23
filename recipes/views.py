from django.shortcuts import render,redirect,get_object_or_404
from .forms import CategoryForm,RecipeForm,RecipeStatusUpdateForm,ReviewForm
from .models import Category,Recipe,Review
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from dashboards.views import role_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
# Create your views here.


@login_required
@role_required(['admin'])
def category_list(request):
    query = request.GET.get("q", "")  # get search input
    categories = Category.objects.all().order_by("-id")

    if query:  # if user typed something
        categories = categories.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    paginator = Paginator(categories, 3)  # show 3 per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "recipes/category_list.html",
        {
            "page_obj": page_obj,
            "query": query,  # pass back query for template
        },
    )

@login_required
@role_required(['admin'])
def add_category(request):
    if request.method=="POST":
        form=CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,'Category add Successfully')
            return redirect("category_list")
    else:
        form=CategoryForm()
    return render(request,"recipes/add_category.html",{"form":form})

@login_required
@role_required(['admin'])
def edit_category(request,category_id):
    category=get_object_or_404(Category,id=category_id)
    if request.method=="POST":
        form=CategoryForm(request.POST,instance=category)
        if form.is_valid():
            form.save()
            messages.success(request,"Category Updated Successfully")
            return redirect("category_list")
    else:
        form=CategoryForm(instance=category)
    return render(request,'recipes/edit_category.html',{"form":form})

@login_required
@role_required(['admin'])
def delete_category(request,category_id):
    category=get_object_or_404(Category,id=category_id)
    category.delete()
    messages.success(request,'Category deleted Successfully')
    return redirect("category_list")


# ----------------------- List COntributor  Recipe ---------------------
@login_required
@role_required(['contributors'])
def my_recipes(request):
    # Base queryset: only contributor’s recipes
    recipes = Recipe.objects.filter(contributor=request.user)

    # ------------------- 🔍 SEARCH -------------------
    query = request.GET.get("q")
    if query:
        recipes = recipes.filter(
            Q(title__icontains=query) |
            Q(ingredients__icontains=query) |
            Q(category__name__icontains=query)
        )

    # ------------------- ↕ SORTING -------------------
    sort_by = request.GET.get("sort", "created_at")  # default: newest
    order = request.GET.get("order", "desc")

    if sort_by in ["created_at", "title", "cooking_time"]:  
        if order == "asc":
            recipes = recipes.order_by(sort_by)
        else:
            recipes = recipes.order_by(f"-{sort_by}")

    # ------------------- 📄 PAGINATION -------------------
    paginator = Paginator(recipes, 3)  # 5 recipes per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "recipes": page_obj,
        "query": query,
        "sort_by": sort_by,
        "order": order,
    }
    return render(request, "recipes/my_recipes.html", context)


# -------------- Add Recipe (Contributor ) -----------
@login_required
@role_required(['contributors'])
def add_recipe(request):
    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.contributor = request.user
            recipe.status = "pending"

            # Extra: avoid duplicate titles by the same contributor
            if Recipe.objects.filter(contributor=request.user, title__iexact=recipe.title).exists():
                messages.error(request, "⚠️ You already added a recipe with this title.")
                return render(request, "recipes/add_recipe.html", {"form": form})

            # Extra: check file size (limit 5MB)
            if recipe.image and recipe.image.size > 5 * 1024 * 1024:
                messages.error(request, "⚠️ Image too large! Please upload files under 5MB.")
                return render(request, "recipes/add_recipe.html", {"form": form})

            recipe.save()
            messages.success(request, "✅ Recipe submitted successfully! Waiting for admin approval.")
            return redirect("my_recipes")
        else:
            messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = RecipeForm()
    return render(request, "recipes/add_recipe.html", {"form": form})


# ----------------------- Edit Recipe (Contributor) -------------
@login_required
@role_required(['contributors'])
def edit_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id, contributor=request.user)

    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            updated_recipe = form.save(commit=False)
            updated_recipe.status = recipe.status  # keep admin’s status
            
            if updated_recipe.image and updated_recipe.image.size > 5 * 1024 * 1024:
                messages.error(request, "⚠️ Image too large! Please upload under 5MB.")
                return render(request, "recipes/edit_recipe.html", {"form": form, "recipe": recipe})
            
            updated_recipe.save()
            messages.success(request, "✅ Recipe updated successfully!")
            return redirect("my_recipes")
        else:
            messages.error(request, "⚠️ Please fix the errors below.")
    else:
        form = RecipeForm(instance=recipe)

    return render(request, "recipes/edit_recipe.html", {"form": form, "recipe": recipe})


# ------------------------ Delete recipe (Contributor) ----------------
@login_required
@role_required(['contributors'])
def delete_recipe(request,recipe_id):
    recipe=get_object_or_404(Recipe,id=recipe_id,contributor=request.user)
    recipe.delete()
    messages.success(request,"Recipe Deleted Successfully !!!!!!!!!!!!")
    return redirect("my_recipes")


# ----------------- List All recipe for Admin
@login_required
@role_required(['admin'])
def manage_recipes(request):
    recipes = Recipe.objects.all().order_by("-created_at")

    # Search
    query = request.GET.get("q", "")
    if query:
        recipes = recipes.filter(title__icontains=query)

    # Filter by status
    status_filter = request.GET.get("status", "")
    if status_filter:
        recipes = recipes.filter(status=status_filter)

    # Pagination
    paginator = Paginator(recipes, 5)  # 2 items per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "recipes/admin/manage_recipes.html", {
        "recipes": page_obj,
        "query": query,
        "status_filter": status_filter
    })
# ------------------- Update (Approve/Reject/Feature) -----------
@login_required
@role_required(['admin'])
def update_recipe_status(request,recipe_id):
    recipe=get_object_or_404(Recipe,id=recipe_id)
    if request.method=="POST":
        form=RecipeStatusUpdateForm(request.POST,instance=recipe)
        if form.is_valid():
            form.save()
            messages.success(request,f"Recipe '{recipe.title}' updated successfully")
            return redirect("manage_recipes")
    else:
        form=RecipeStatusUpdateForm(instance=recipe)
    return render(request,"recipes/admin/update_recipe.html",{"form":form,"recipe":recipe})

# ---------------- Delete Recipe -----------------
@login_required
@role_required(['admin'])
def delete_recipe(request,recipe_id):
    recipe=get_object_or_404(Recipe,id=recipe_id)
    recipe.delete()
    messages.success(request,f"Recipe '{recipe.title}' delete Successfully")
    return redirect("manage_recipes")

# ---------------- VIew Recipes Details ----------------
@login_required
@role_required(['admin'])
def view_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    # Split fields safely
    ingredients = recipe.ingredients.split(",") if recipe.ingredients else []
    steps = recipe.steps.split("\n") if recipe.steps else []

    context = {
        "recipe": recipe,
        "ingredients": [i.strip() for i in ingredients if i.strip()],
        "steps": [s.strip() for s in steps if s.strip()],
    }
    return render(request, "recipes/admin/view_recipe.html", context)



# --------------------------------- Browse Recipes (User) ------------
@login_required
@role_required(['user'])
def browse_recipes(request):
    recipes=Recipe.objects.filter(status="approved").select_related("category")
    # Search
    query=request.GET.get("q","")
    if query:
        recipes = recipes.filter(
            Q(title__icontains=query) |
            Q(ingredients__icontains=query) |
            Q(category__name__icontains=query)
        )
    # Filter by category
    category_id=request.GET.get("category","")
    if category_id:
        recipes = recipes.filter(category_id=category_id)
    # ↕ Sorting
    sort_by = request.GET.get("sort", "created_at")
    order = request.GET.get("order", "desc")
    if sort_by in ["created_at", "title", "cooking_time"]:
        if order == "asc":
            recipes = recipes.order_by(sort_by)
        else:
            recipes = recipes.order_by(f"-{sort_by}")
    # 📄 Pagination
    paginator = Paginator(recipes, 3)  
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()

    return render(request, "recipes/user/browse_recipes.html", {
        "recipes": page_obj,
        "query": query,
        "sort_by": sort_by,
        "order": order,
        "categories": categories,
        "selected_category": category_id,
    })

# ---------------- Recipe Detail View -------------------------
from django.db.models import Q
from .utils import get_similar_recipes  # (we created earlier)

@login_required
@role_required(['user'])
def recipe_detail(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id, status="approved")
    ingredients = [i.strip() for i in recipe.ingredients.split(",")] if recipe.ingredients else []
    steps = [s.strip() for s in recipe.steps.split("\n")] if recipe.steps else []
    is_favorite = recipe.favorites.filter(id=request.user.id).exists()

    # Similar recipes
    related_recipes = (
        Recipe.objects.filter(category=recipe.category, status="approved")
        .exclude(id=recipe.id)
        .select_related("contributor", "category")[:3]
    )

    # Comments + Ratings
    comments = recipe.reviews.select_related("user").all().order_by("-created_at")
    user_review = recipe.reviews.filter(user=request.user).first()

    if request.method == "POST":
        comment_text = request.POST.get("comment", "").strip()
        rating_value = int(request.POST.get("rating", 0))
        if comment_text or rating_value:
            review, created = Review.objects.get_or_create(recipe=recipe, user=request.user)
            review.comment = comment_text
            review.rating = rating_value
            review.save()
            messages.success(request, "Your review has been submitted.")
            return redirect("recipe_detail", recipe_id=recipe.id)

    return render(request, "recipes/user/recipe_detail.html", {
        "recipe": recipe,
        "ingredients": ingredients,
        "steps": steps,
        "is_favorite": is_favorite,
        "similar_recipes": related_recipes,
        "comments": comments,
        "user_review": user_review,
    })


# ------------------ Add/Remove Favorites ------------------
@login_required
@role_required(['user'])
def toggle_favorite(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id, status="approved")
    user = request.user

    if recipe.favorites.filter(id=user.id).exists():
        recipe.favorites.remove(user)
        favorited = False
    else:
        recipe.favorites.add(user)
        favorited = True

    return JsonResponse({"favorited": favorited})


@login_required
@role_required(['user'])
def favorites_list(request):
    # fetch recipes the current user has favorited
    recipes = request.user.favorite_recipes.filter(status="approved").select_related("category", "contributor")

    # 🔍 Optional: search inside favorites
    query = request.GET.get("q", "")
    if query:
        recipes = recipes.filter(
            Q(title__icontains=query) |
            Q(ingredients__icontains=query) |
            Q(category__name__icontains=query)
        )

    # ↕ Sorting
    sort_by = request.GET.get("sort", "created_at")
    order = request.GET.get("order", "desc")
    if sort_by in ["created_at", "title", "cooking_time"]:
        if order == "asc":
            recipes = recipes.order_by(sort_by)
        else:
            recipes = recipes.order_by(f"-{sort_by}")

    # 📄 Pagination
    paginator = Paginator(recipes, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "recipes/user/favorites_list.html", {
        "recipes": page_obj,
        "query": query,
        "sort_by": sort_by,
        "order": order,
    })


# ------------------ Trending Recipe ------------------------
from .utils import trending_score,get_recommended_for_user
@login_required
@role_required(['user'])
def trending_recipes(request):
    recipes = Recipe.objects.filter(status="approved")
    recipes = sorted(recipes, key=lambda r: trending_score(r), reverse=True)[:10]

    return render(request, "recipes/user/trending_recipes.html", {
        "recipes": recipes
    })

@login_required
@role_required(['user'])
def recommended_recipes(request):
    recipes = get_recommended_for_user(request.user, limit=10)
    return render(request, "recipes/user/recommended_recipes.html", {
        "recipes": recipes
    })



# ------------------ Review ----------------------
@login_required
def add_review(request,recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id, status="approved")
    review, created = Review.objects.get_or_create(recipe=recipe, user=request.user)
    if request.method=="POST":
        form=ReviewForm(Review,instance=review)
        if form.is_valid():
            form.save()
            messages.success(request,"Your review has been added successfully")
            return redirect('recipe_detail', recipe_id=recipe.id)
    else:
        form=ReviewForm(instance=review)
    return render(request, 'recipes/add_review.html', {'form': form, 'recipe': recipe})


@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    recipe_id = review.recipe.id
    review.delete()
    messages.success(request, "Your review has been deleted.")
    return redirect('recipe_detail', recipe_id=recipe_id)



# ---------------------- Contributor: View Comments on Their Recipes -----------------------
@login_required
@role_required(['contributors'])
def view_recipe_reviews(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id, contributor=request.user)
    reviews = recipe.reviews.select_related('user').order_by('-created_at')

    # Calculate average rating
    avg_rating = recipe.average_rating()

    return render(request, 'recipes/contributor/view_recipe_reviews.html', {
        'recipe': recipe,
        'reviews': reviews,
        'avg_rating': avg_rating,
    })
