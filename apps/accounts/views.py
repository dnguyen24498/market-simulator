from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.http import HttpResponseRedirect
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import check_for_language
from django.views.generic import View


class LoginView(DjangoLoginView):
    template_name = 'public/login.html'
    next_page = reverse_lazy('player_dashboard')

    def form_valid(self, form):
        response = super().form_valid(form)
        user = form.get_user()
        if user.preferred_language and user.preferred_language != 'en':
            response.set_cookie(
                settings.LANGUAGE_COOKIE_NAME, user.preferred_language,
                max_age=365 * 24 * 60 * 60,
                path='/',
                samesite='Lax',
            )
        return response


class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('login')


class SetLanguageView(View):
    def post(self, request):
        lang_code = request.POST.get('language', '')
        next_url = request.POST.get('next', '/')
        if lang_code and check_for_language(lang_code):
            if request.user.is_authenticated:
                request.user.preferred_language = lang_code
                request.user.save(update_fields=['preferred_language'])
            response = HttpResponseRedirect(next_url)
            response.set_cookie(
                settings.LANGUAGE_COOKIE_NAME, lang_code,
                max_age=365 * 24 * 60 * 60,
                path='/',
                samesite='Lax',
            )
            return response
        return redirect(next_url)
