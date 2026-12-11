import django_filters  # type: ignore
from django.core.mail import send_mail  # type: ignore
from django.db.models import Avg  # type: ignore
from django.shortcuts import get_object_or_404  # type: ignore
from django.utils.crypto import get_random_string  # type: ignore
from django_filters.rest_framework import DjangoFilterBackend  # type: ignore
from rest_framework import filters, status, viewsets  # type: ignore
from rest_framework.decorators import (    # type: ignore
    api_view,
    permission_classes
)
from rest_framework.decorators import action  # type: ignore
from rest_framework.exceptions import MethodNotAllowed  # type: ignore
from rest_framework.permissions import (  # type: ignore
    AllowAny,
    IsAuthenticated,
)
from rest_framework.response import Response  # type: ignore
from rest_framework_simplejwt.tokens import AccessToken  # type: ignore

from api.permissions import (  # type: ignore
    IsAdmin,
    IsAdminOrReadOnly,
    IsAuthorModeratorAdminOrReadOnly,
)
from api.v1.serializers import (
    CategorySerializer,
    CommentSerializer,
    GenreSerializer,
    ReviewSerializer,
    SignupSerializer,
    TitleReadSerializer,
    TitleWriteSerializer,
    TokenSerializer,
    UserSerializer,
)
from reviews.models import (
    Category,
    Comment,
    Genre,
    Review,
    Title,
    User,
)


class CreateDeleteOnlyMixin:
    http_method_names = ['get', 'post', 'delete']

    def retrieve(self, request, *args, **kwargs):
        raise MethodNotAllowed(request.method)


class CategoryViewSet(CreateDeleteOnlyMixin, viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = (IsAdminOrReadOnly,)
    lookup_field = 'slug'
    search_fields = ('name',)
    filter_backends = (filters.SearchFilter,)


class GenreViewSet(CreateDeleteOnlyMixin, viewsets.ModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = (IsAdminOrReadOnly,)
    lookup_field = 'slug'
    filter_backends = (filters.SearchFilter,)
    search_fields = ('name',)


@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    serializer = SignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    username = serializer.validated_data['username']
    email = serializer.validated_data['email']

    user, _ = User.objects.get_or_create(
        username=username, defaults={'email': email},
    )
    user.email = email
    user.confirmation_code = get_random_string(30)
    user.save()

    send_mail(
        'Код подтверждения YaMDb',
        f'Ваш код подтверждения: {user.confirmation_code}',
        'yamdb@example.com',
        [email],
        fail_silently=False,
    )
    return Response({'email': email, 'username': username})


@api_view(['POST'])
@permission_classes([AllowAny])
def get_token(request):
    serializer = TokenSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    username = serializer.validated_data['username']
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return Response(
            {'detail': 'Пользователь не найден'},
            status=status.HTTP_404_NOT_FOUND,
        )
    if user.confirmation_code != request.data.get('confirmation_code'):
        return Response(
            {'confirmation_code': 'Неверный код подтверждения'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return Response({'token': str(AccessToken.for_user(user))})


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (IsAdmin,)
    lookup_field = 'username'
    filter_backends = (filters.SearchFilter,)
    search_fields = ('username',)
    http_method_names = ['get', 'post', 'patch', 'delete']

    @action(
        detail=False, methods=['get', 'patch'],
        permission_classes=[IsAuthenticated],
    )
    def me(self, request):
        if request.method == 'PATCH':
            payload = {key: value for key, value in request.data.items()}
            if not request.user.is_admin:
                payload.pop('role', None)
            serializer = UserSerializer(
                request.user,
                data=payload,
                partial=True,
                context={'request': request},
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        return Response(
            UserSerializer(
                request.user,
                context={'request': request}
            ).data
        )


class TitleFilterSet(django_filters.FilterSet):
    category = django_filters.CharFilter(field_name='category__slug')
    genre = django_filters.CharFilter(
        field_name='genre__slug',
        method='filter_genre',
    )
    name = django_filters.CharFilter(
        field_name='name',
        lookup_expr='icontains'
    )
    year = django_filters.NumberFilter(field_name='year')

    class Meta:
        model = Title
        fields = ('category', 'genre', 'name', 'year')

    def filter_genre(self, queryset, name, value):
        return queryset.filter(genre__slug=value).distinct()


class TitleViewSet(viewsets.ModelViewSet):
    queryset = Title.objects.all().annotate(rating=Avg('reviews__score'))
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (DjangoFilterBackend,)
    filterset_class = TitleFilterSet
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_serializer_class(self):
        if self.action in ('retrieve', 'list'):
            return TitleReadSerializer
        return TitleWriteSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    permission_classes = (IsAuthorModeratorAdminOrReadOnly,)
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        title_id = self.kwargs['title_id']
        return Review.objects.filter(title=title_id)

    def perform_create(self, serializer):
        title = get_object_or_404(
            Title,
            id=self.kwargs['title_id']
        )
        serializer.save(
            author=self.request.user,
            title=title,
        )


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = (IsAuthorModeratorAdminOrReadOnly,)
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        review_id = self.kwargs['review_id']
        return Comment.objects.filter(review=review_id)

    def perform_create(self, serializer):
        review = get_object_or_404(
            Review,
            id=self.kwargs['review_id'],
            title_id=self.kwargs['title_id'],
        )
        serializer.save(
            author=self.request.user,
            review=review,
        )
