from django.urls import include, path  # type: ignore

urlpatterns = [
    path('v1/', include('api.v1.urls')),
]
