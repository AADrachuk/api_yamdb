from django.urls import include, path  # type: ignore
from rest_framework import routers  # type: ignore

from api.v1 import views

app_name = 'api'

router = routers.DefaultRouter()
router.register('categories', views.CategoryViewSet, basename='categories')
router.register('genres', views.GenreViewSet, basename='genres')
router.register('titles', views.TitleViewSet, basename='titles')
router.register('users', views.UserViewSet, basename='users')

reviews_list = views.ReviewViewSet.as_view({
    'get': 'list',
    'post': 'create'
})
reviews_detail = views.ReviewViewSet.as_view({
    'get': 'retrieve',
    'patch': 'partial_update',
    'delete': 'destroy',
})
comments_list = views.CommentViewSet.as_view({
    'get': 'list',
    'post': 'create'
})
comments_detail = views.CommentViewSet.as_view({
    'get': 'retrieve',
    'patch': 'partial_update',
    'delete': 'destroy',
})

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
    path(
        'titles/<int:title_id>/reviews/',
        reviews_list, name='reviews-list'
    ),
    path(
        'titles/<int:title_id>/reviews/<int:pk>/',
        reviews_detail, name='reviews-detail',
    ),
    path(
        'titles/<int:title_id>/reviews/<int:review_id>/comments/',
        comments_list,
        name='comments-list'
    ),
    path(
        'titles/<int:title_id>/reviews/<int:review_id>/comments/<int:pk>/',
        comments_detail,
        name='comments-detail',
    ),
    path('', include(router.urls)),
]
