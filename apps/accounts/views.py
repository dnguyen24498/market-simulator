from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import View


class LoginView(DjangoLoginView):
    template_name = 'public/login.html'
    next_page = reverse_lazy('player_dashboard')


class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('login')
