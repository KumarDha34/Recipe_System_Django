from datetime import datetime, timezone
from .models import Recipe
from accounts.models import CustomUser


def trending_score(recipe):
    age_days = (datetime.now(timezone.utc) - recipe.created_at).days + 1
    return (recipe.views + recipe.favorites.count()) / age_days


def get_similar_recipes(recipe, limit=5):
    # First: same category
    qs = Recipe.objects.filter(
        category=recipe.category,
        status="approved"
    ).exclude(id=recipe.id)

    # If not enough, add ingredient-based matches
    if qs.count() < limit and recipe.ingredients:
        ingredients = [i.strip() for i in recipe.ingredients.split(",") if i.strip()]
        for ing in ingredients:
            qs = qs | Recipe.objects.filter(
                ingredients__icontains=ing,
                status="approved"
            ).exclude(id=recipe.id)

    # Final fallback: random recipes
    if qs.count() < limit:
        qs = qs | Recipe.objects.filter(status="approved").exclude(id=recipe.id).order_by("?")

    return qs.distinct()[:limit]


def get_recommended_for_user(user, limit=5):
    # Get all recipes the user has favorited
    user_favs = user.favorite_recipes.all()
    if not user_favs.exists():
        return Recipe.objects.filter(status="approved").order_by("?")[:limit]

    # Find other users who liked the same recipes
    other_users = CustomUser.objects.filter(
        favorite_recipes__in=user_favs
    ).exclude(id=user.id).distinct()

    # Get their favorites
    recommended = Recipe.objects.filter(
        favorites__in=other_users,
        status="approved"
    ).exclude(id__in=user_favs.values_list("id", flat=True)).distinct()

    return recommended[:limit]
