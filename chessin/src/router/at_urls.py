# urls.py
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from django.http import JsonResponse

from chessin.src.Api import AccountApi, AuthApi, UserApi
# from chessin.src.Api.TimeApi import TimeApiViewSet


# ---------------------------------------------------------------------------
# API ROOT
# ---------------------------------------------------------------------------
def api_root(request):
    return JsonResponse({
        "message": "Chess API v1",
        "endpoints": {
            # ── Auth ─────────────────────────────────────────────
            "login":          "/api/auth/login/",
            "register":       "/api/auth/register/",
            "logout":         "/api/auth/logout/",
            "refresh":        "/api/auth/refresh/",
            "users":          "/api/auth/users/",
            "accounts":       "/api/auth/accounts/",
            # "time_controls":  "/api/auth/time-controls/",

        }
    })


# ---------------------------------------------------------------------------
# DRF ViewSets
# ---------------------------------------------------------------------------
router = DefaultRouter()
router.register(r'auth/users',         UserApi.UserApiViewSet, basename='users')
router.register(r'auth/accounts',      AccountApi.AccountApi,  basename='accounts')
# router.register(r'auth/time-controls', TimeApiViewSet,          basename='time-controls')


# ---------------------------------------------------------------------------
# Auth endpoints
# ---------------------------------------------------------------------------
auth_patterns = [
    path('login/',    AuthApi.login,         name='api-login'),
    path('register/', AuthApi.register,      name='api-register'),
    path('logout/',   AuthApi.logout,        name='api-logout'),
    path('refresh/',  AuthApi.refresh_token, name='api-refresh'),
]





# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
urlpatterns = [
    path('', api_root, name='api-root'),
    path('api/auth/', include(auth_patterns)),
    path('api/', include(router.urls)),
]