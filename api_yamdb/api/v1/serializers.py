from django.contrib.auth import get_user_model  # type: ignore
from django.contrib.auth.tokens import default_token_generator  # type: ignore
from django.utils import timezone  # type: ignore
from rest_framework import serializers  # type: ignore

from api_yamdb.constants import (
    EMAIL_DUPLICATE_ERROR,
    EMAIL_MAX_LENGTH,
    FORBIDDEN_USERNAME,
    FORBIDDEN_USERNAME_ERROR,
    MAX_SCORE,
    MIN_SCORE,
    NAME_MAX_LENGTH,
    ONLY_ONE_REVIEW_ERROR,
    SCORE_RANGE_ERROR,
    TOKEN_VALIDATE_ERROR,
    VALIDATE_YEAR_ERROR,
    USERNAME_DUPLICATE_ERROR,
    USERNAME_REGEX,
)
from reviews.models import Category, Comment, Genre, Review, Title

User = get_user_model()


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('name', 'slug')


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ('name', 'slug')


class SignupSerializer(serializers.Serializer):
    email = serializers.EmailField(
        max_length=EMAIL_MAX_LENGTH,
    )
    username = serializers.RegexField(
        USERNAME_REGEX,
        max_length=NAME_MAX_LENGTH,
    )

    def validate_username(self, value):
        if value == FORBIDDEN_USERNAME:
            raise serializers.ValidationError(
                FORBIDDEN_USERNAME_ERROR
            )
        return value

    def validate(self, data):
        username = data.get('username')
        email = data.get('email')
        if User.objects.filter(
            email=email
        ).exclude(username=username).exists():
            raise serializers.ValidationError(
                {'email': EMAIL_DUPLICATE_ERROR}
            )
        if User.objects.filter(
            username=username
        ).exclude(email=email).exists():
            raise serializers.ValidationError(
                {'username': USERNAME_DUPLICATE_ERROR}
            )
        return data


class TokenSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    confirmation_code = serializers.CharField(required=True)

    def validate(self, data):
        user = self.context['user']
        if not default_token_generator.check_token(
            user,
            data.get('confirmation_code')
        ):
            raise serializers.ValidationError(TOKEN_VALIDATE_ERROR)
        return data


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name', 'bio', 'role',
        )

    def validate(self, data):
        request = self.context.get('request')
        if request and not request.user.is_admin and 'role' in data:
            data.pop('role')
        return data


class TitleReadSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    genre = GenreSerializer(many=True, read_only=True)
    rating = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Title
        fields = (
            'id', 'name', 'year', 'rating', 'description', 'genre', 'category',
        )


class TitleWriteSerializer(serializers.ModelSerializer):
    year = serializers.IntegerField()
    category = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Category.objects.all(),
    )
    genre = serializers.SlugRelatedField(
        slug_field='slug',
        many=True,
        queryset=Genre.objects.all(),
    )

    class Meta:
        model = Title
        fields = ('id', 'name', 'year', 'description', 'genre', 'category')

    def validate_year(self, value):
        if value > timezone.now().year:
            raise serializers.ValidationError(VALIDATE_YEAR_ERROR)
        return value

    def to_representation(self, instance):
        return TitleReadSerializer(
            instance,
            context=self.context,
        ).data


class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True,
    )
    score = serializers.IntegerField()

    class Meta:
        model = Review
        fields = ('id', 'text', 'author', 'score', 'pub_date')

    def validate_score(self, value):
        if not MIN_SCORE <= value <= MAX_SCORE:
            raise serializers.ValidationError(SCORE_RANGE_ERROR)
        return value

    def validate(self, data):
        request = self.context.get('request')
        if (
            request
            and request.user.is_authenticated
            and request.method == 'POST'
        ):
            title_id = self.context['view'].kwargs['title_id']
            if Review.objects.filter(
                author=request.user,
                title_id=title_id,
            ).exists():
                raise serializers.ValidationError(ONLY_ONE_REVIEW_ERROR)
        return data


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SlugRelatedField(
        slug_field='username', read_only=True,
    )

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date')
