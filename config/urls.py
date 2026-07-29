from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from config.views import handler403_view

urlpatterns = [
    path('', TemplateView.as_view(template_name='public/home.html'), name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls')),
    path('player/', include('apps.player.urls')),
    path('facilitator/', include('apps.facilitator.urls')),
]

handler403 = handler403_view
