from django.contrib import admin
from .models import AssessorProfile, CompetitionActivity, CompetitionDay, Score, Subcategory, Team


@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'code_prefix', 'is_band')
    list_filter = ('category', 'is_band')
    search_fields = ('name', 'code_prefix')


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'category', 'subcategory', 'region', 'is_active')
    list_filter = ('category', 'subcategory', 'is_active')
    search_fields = ('code', 'name', 'region', 'school_or_group')


@admin.register(CompetitionDay)
class CompetitionDayAdmin(admin.ModelAdmin):
    list_display = ('number', 'name')


@admin.register(CompetitionActivity)
class CompetitionActivityAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'day', 'activity_type', 'max_points', 'is_active')
    list_filter = ('day', 'activity_type', 'is_active')


@admin.register(AssessorProfile)
class AssessorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'display_name')
    filter_horizontal = ('assigned_activities',)


@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ('team', 'activity', 'points', 'assessor', 'updated_at')
    list_filter = ('activity', 'team__category', 'team__subcategory', 'assessor')
    search_fields = ('team__code', 'team__name', 'comment')
