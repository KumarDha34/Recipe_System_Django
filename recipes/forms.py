from django import forms
from .models import Category,Recipe,Review


# ---------------------------- Category Form --------------------
class CategoryForm(forms.ModelForm):
    class Meta:
        model=Category
        fields=['name','description']
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "w-full mt-2 border-gray-300 rounded-lg shadow-sm focus:ring-indigo-500 focus:border-indigo-500"
            }),
            "description": forms.Textarea(attrs={
                "class": "w-full mt-2 border-gray-300 rounded-lg shadow-sm focus:ring-indigo-500 focus:border-indigo-500",
                "rows": 3
            })
        }


# ------------------ Recipe Form ---------------------------

class RecipeForm(forms.ModelForm):
    class Meta:
        model=Recipe
        fields = ["title", "category", "ingredients", "steps", "cooking_time", "image"]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'ingredients': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'steps': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'cooking_time': forms.NumberInput(attrs={'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    # ----- Title ----------
    def clean_title(self):
        title=self.cleaned_data.get('title')
        if not title:
            raise forms.ValidationError("Recipe Title is required")
        if len(title)<5:
            raise forms.ValidationError("Recipe Title must be at least 5 characters")
        return title
    
    # ------- Category -------
    def clean_category(self):
        category=self.cleaned_data.get("category")
        if not category:
            raise forms.ValidationError("Category is required")
        return category
    
    # -------- Ingrediants --------
    def clean_ingredients(self):
        ingredients=self.cleaned_data.get("ingredients")
        if not ingredients:
            raise forms.ValidationError("Ingredients are required")
        if len(ingredients.split(","))<2:
            raise forms.ValidationError("Please provide a least 2 ingredients")
        return ingredients
    
    # ---------- steps ---------------
    def clean_steps(self):
        steps=self.cleaned_data.get("steps")
        if not steps:
            raise forms.ValidationError("Steps are required")
        if len(steps)<20:
            raise forms.ValidationError(" Steps must be at least 20 characters long ")
        return steps
    
    # ------------ cooking_time -----------
    def clean_cooking_time(self):
        cooking_time=self.cleaned_data.get("cooking_time")
        if not cooking_time:
            raise forms.ValidationError("Cooking time is required")
        if cooking_time<=0:
            raise forms.ValidationError("Cooking time must be greater than 0 minutes")
        if cooking_time>1440:
            raise forms.ValidationError("Cooking time cannot exceed 24 hours (1440 minutes).")
        return cooking_time
    
    # ---- Image ----
    def clean_image(self):
        image = self.cleaned_data.get("image")
        if not image:
            raise forms.ValidationError("Recipe image is required.")
        if image.size > 2 * 1024 * 1024:  # 2 MB
            raise forms.ValidationError("Image size cannot exceed 2MB.")
        if not image.name.lower().endswith(('.png', '.jpg', '.jpeg')):
            raise forms.ValidationError("Only .png, .jpg, and .jpeg images are allowed.")
        return image
    

# ---------------- Recipe Status Update (Admin Dashboard) --------------
class RecipeStatusUpdateForm(forms.ModelForm):
    class Meta:
        model=Recipe
        fields=["status","is_featured"]

        status = forms.ChoiceField(
        choices=Recipe.STATUS_CHOICES,
        widget=forms.Select(attrs={"class": "form-control"})
    )
    is_featured = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"})
    )


# ----------------------- Review Form ----------------------
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5, 'class': 'form-control'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Write your review...'}),
        }