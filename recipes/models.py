from django.db import models
from accounts.models import CustomUser
from django.utils.text import slugify
from django.conf import settings
# Create your models here.
class Category(models.Model):
    name=models.CharField(max_length=100,unique=True)
    description=models.TextField(blank=True,null=True)

    def __str__(self):
        return self.name

# Recipe Models
class Recipe(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    )

    contributor = models.ForeignKey(
        "accounts.CustomUser",   # better to use app reference to avoid circular imports
        on_delete=models.CASCADE,
        limit_choices_to={"role": "contributors"},
        related_name="recipes"
    )
    title = models.CharField(max_length=200, unique=True, db_index=True)
    slug = models.SlugField(max_length=220, unique=True, blank=True)

    category = models.ForeignKey(
        "recipes.Category", 
        on_delete=models.CASCADE, 
        related_name="recipes"
    )
    favorites = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="favorite_recipes",
        blank=True
    )
    ingredients = models.TextField(help_text="List ingredients separated by commas.")
    steps = models.TextField(help_text="Provide step-by-step cooking instructions.")
    cooking_time = models.PositiveIntegerField(help_text="Cooking time in minutes")

    image = models.ImageField(
        upload_to="recipes/",
        blank=True,
        null=True,
        help_text="Upload a recipe image (JPG, PNG, max 2MB)."
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)  # ✅ track edits

    # optional fields for market adaptation
    prep_time = models.PositiveIntegerField(
        help_text="Preparation time in minutes", 
        blank=True, 
        null=True
    )
    servings = models.PositiveIntegerField(
        help_text="Number of people this recipe serves", 
        blank=True, 
        null=True
    )
    views = models.PositiveIntegerField(default=0)  # ✅ for analytics
    is_featured = models.BooleanField(default=False)  # ✅ highlight in UI

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["title", "status"]),
            models.Index(fields=["created_at"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

    def is_approved(self):
        return self.status == "approved"

    def estimated_total_time(self):
        """Return total prep + cooking time if prep_time is given"""
        return (self.prep_time or 0) + self.cooking_time
    

# Review & Rating Model
class Review(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        related_name="reviews",
        on_delete=models.CASCADE
    )
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )
    comment = models.TextField(blank=True)
    rating = models.PositiveSmallIntegerField(default=0)  # 1–5 scale
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('recipe', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} → {self.recipe.title} ({self.rating}★)"

# Extend Recipe model with a helper method
def average_rating(self):
    reviews = self.reviews.all()
    if reviews.exists():
        return round(sum(r.rating for r in reviews) / reviews.count(), 1)
    return 0

Recipe.add_to_class("average_rating", average_rating)