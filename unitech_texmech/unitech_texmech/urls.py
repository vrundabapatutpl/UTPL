from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from core.views import dashboard_view
from core import views_masters, views_config, views_documents, views_print, views_settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('', dashboard_view, name='dashboard'),
    
    # Masters
    path('customers/', views_masters.customer_list, name='customer_list'),
    path('customers/add/', views_masters.customer_create, name='customer_create'),
    path('customers/<int:pk>/edit/', views_masters.customer_edit, name='customer_edit'),
    path('customers/search/', views_masters.customer_search, name='customer_search'),
    
    # Documents
    path('documents/calc-taxes/', views_documents.hx_calculate_taxes, name='hx_calculate_taxes'),
    path('documents/<int:pk>/print/', views_print.document_print, name='document_print'),
    path('documents/<str:doc_type>/', views_documents.document_list, name='document_list'),
    path('documents/<str:doc_type>/add/', views_documents.document_create, name='document_create'),
    path('documents/<str:doc_type>/<int:pk>/edit/', views_documents.document_edit, name='document_edit'),
    
    path('items/', views_masters.item_list, name='item_list'),
    path('items/add/', views_masters.item_create, name='item_create'),
    path('items/<int:pk>/edit/', views_masters.item_edit, name='item_edit'),
    path('items/search/', views_masters.item_search, name='item_search'),
    
    # Configuration / Admin
    path('settings/', views_settings.settings_dashboard, name='settings_dashboard'),
    path('settings/series/', views_config.series_list, name='series_list'),
    path('settings/series/add/', views_config.series_create, name='series_create'),
    path('settings/series/<int:pk>/edit/', views_config.series_edit, name='series_edit'),
    
    path('settings/users/', views_settings.user_list, name='user_list'),
    path('settings/users/add/', views_settings.user_create, name='user_create'),
    path('settings/users/<int:pk>/edit/', views_settings.user_edit, name='user_edit'),
    
    path('settings/reports/export/', views_settings.export_documents_csv, name='export_documents_csv'),
]
