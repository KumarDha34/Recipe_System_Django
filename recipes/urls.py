from django.urls import path
from . import views
urlpatterns = [
    # -------------------- Category Management (Admin Dashboard) ----------------------
    path("admin-dashboard/categories/",views.category_list,name='category_list'),
    path("admin-dashboard/categories/add/",views.add_category,name='add_category'),
    path("admin-dashboard/categories/edit/<int:category_id>/",views.edit_category,name='edit_category'),
    path("admin-dashboard/categories/delete/<int:category_id>/",views.delete_category,name='delete_category'),

    # ------------------------- Recipe Management (Contributor Dashboard) ---------------
    path("contributor-dashboard/my-recipes/",views.my_recipes,name="my_recipes"),
    path("contributor-dashboard/recipes/add/",views.add_recipe,name="add_recipe"),
    path("contributor-dashboard/recipes/edit/<int:recipe_id>/",views.edit_recipe,name="edit_recipe"),
    path("contributor-dashboard/recipes/delete/<int:recipe_id>/",views.delete_recipe,name="delete_recipe"),

    # ------------------- Recipe Status Update (Admin Dashboard) ------------
    path("admin-dashboard/recipes/", views.manage_recipes, name="manage_recipes"),
    path("admin-dashboard/recipes/<int:recipe_id>/view/", views.view_recipe, name="view_recipe"),
    path("admin-dashboard/recipes/<int:recipe_id>/update/", views.update_recipe_status, name="update_recipe_status"),
    path("admin-dashboard/recipes/<int:recipe_id>/delete/", views.delete_recipe, name="delete_recipe"),

    #-------------------- FInding Recipe (User Dashboard) ----------
    path("browse/", views.browse_recipes, name="browse_recipes"),
    path("recipe/<int:recipe_id>/", views.recipe_detail, name="recipe_detail"),
    path("recipe/<int:recipe_id>/favorite/", views.toggle_favorite, name="toggle_favorite"),
    path("favorites/", views.favorites_list, name="favorites_list"),

    # -------------------- Recommendation ---------------
    path("trending/", views.trending_recipes, name="trending_recipes"),
    path("recommended/", views.recommended_recipes, name="recommended_recipes"),
    path("<int:recipe_id>/", views.recipe_detail, name="recipe_detail"),

    # -------------------- Review --------------------------
    path('<int:recipe_id>/add-review/', views.add_review, name='add_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('contributor/recipe/<int:recipe_id>/reviews/', views.view_recipe_reviews, name='view_recipe_reviews'),

]
