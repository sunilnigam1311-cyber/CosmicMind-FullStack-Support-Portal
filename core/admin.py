from django.contrib import admin


from .models import IssueTopic, SolutionStrategy

class SolutionStrategyInline(admin.TabularInline):
    model = SolutionStrategy
    extra = 1 # This explicitly tells Django to provide an empty row to click and add more solutions!

@admin.register(IssueTopic)
class IssueTopicAdmin(admin.ModelAdmin):
    list_display = ('title', 'keyword')
    inlines = [SolutionStrategyInline]
# Register your models here.
