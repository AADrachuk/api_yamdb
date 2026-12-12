from django.urls import include, path  # type: ignore
from rest_framework import routers  # type: ignore

from api.v1 import views
from api_yamdb.constants import (
    ROUT_TITLE_ID_REGEX,
    ROUT_REVIEW_ID_REGEX,
)

app_name = 'api'

router = routers.DefaultRouter()
router.register('categories', views.CategoryViewSet, basename='categories')
router.register('genres', views.GenreViewSet, basename='genres')
router.register('titles', views.TitleViewSet, basename='titles')
router.register('users', views.UserViewSet, basename='users')
router.register(
    rf'titles/{ROUT_TITLE_ID_REGEX}/reviews',
    views.ReviewViewSet,
    basename='reviews',
)
router.register(
    rf'titles/{ROUT_TITLE_ID_REGEX}/reviews/{ROUT_REVIEW_ID_REGEX}/comments',
    views.CommentViewSet,
    basename='comments',
)

urlpatterns = [
    path(
        'auth/signup/',
        views.signup,
        name='signup'
    ),
    path(
        'auth/token/',
        views.get_token,
        name='token'
    ),
    path('', include(router.urls)),
]
