from django.contrib import admin
from .models import Item, Claim


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'item_type', 'category', 'user', 'location', 'item_date', 'status', 'created_at')
    list_filter = ('item_type', 'status', 'category', 'created_at')
    search_fields = ('title', 'description', 'location', 'user__username')
    date_hierarchy = 'created_at'


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ('item', 'claimant', 'contact_phone', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('item__title', 'claimant__username', 'proof_description', 'contact_phone')
    date_hierarchy = 'created_at'
