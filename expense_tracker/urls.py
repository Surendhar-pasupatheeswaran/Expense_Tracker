from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from accounts import views  # Import from the correct app

urlpatterns = [
    path('', lambda request: redirect('accounts/login/')),  # Redirect homepage to login
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('download_report/', views.download_report, name='download_report'),
]
