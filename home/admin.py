from django.contrib import admin
from projects.models import Project, Category, Rating

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'creator', 'category', 'average_rating', 'is_featured', 'created_at')
    list_filter = ('is_featured', 'category')
    search_fields = ('title', 'details')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('project', 'user', 'value')
    list_filter = ('value',)
    search_fields = ('project__title', 'user__username')
