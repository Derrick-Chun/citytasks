from django.contrib import admin
from .models import Category, Request, StatusUpdate

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'sla_hours')

@admin.register(Request)
class RequestAdmin(admin.ModelAdmin):
    list_display = ('id','title','category','priority','status','created_by','sla_due')
    list_filter = ('category','priority','status')
    search_fields = ('title','description')

@admin.register(StatusUpdate)
class StatusUpdateAdmin(admin.ModelAdmin):
    list_display = ('request','status','changed_by','created_at')
