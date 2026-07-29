from django.shortcuts import render


def handler403_view(request, exception=None):
    response = render(request, '403.html')
    response.status_code = 403
    return response
