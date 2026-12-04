from django.urls import path
from . import views

urlpatterns = [
    # Dashboard & Auth
    path('', views.dashboard_view, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Reporting
    path('report-lost/', views.report_lost_view, name='report_lost'),
    path('report-found/', views.report_found_view, name='report_found'),

    # Browse & Details
    path('browse/', views.browse_items_view, name='browse_items'),
    path('item/<int:pk>/', views.item_detail_view, name='item_detail'),
    path('item/<int:pk>/claim/', views.submit_claim_view, name='submit_claim'),
    path('item/<int:pk>/edit/', views.item_edit_view, name='item_edit'),
    path('item/<int:pk>/delete/', views.item_delete_view, name='item_delete'),
    path('item/<int:pk>/recover/', views.mark_recovered_view, name='mark_recovered'),
    
    # Claim & Handover Management (For Item Reporter)
    path('item/<int:pk>/claims/', views.item_claims_view, name='item_claims'),
    path('claim/<int:claim_id>/accept/', views.accept_claim_view, name='accept_claim'),
    path('claim/<int:claim_id>/reject/', views.reject_claim_view, name='reject_claim'),

    # User History & Tracking
    path('my-reports/', views.my_reports_view, name='my_reports'),
    path('my-claims/', views.my_claims_view, name='my_claims'),
]
