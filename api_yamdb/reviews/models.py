from datetime import date  # type: ignore

from django.contrib.auth.models import AbstractUser  # type: ignore
from django.core.exceptions import ValidationError  # type: ignore
from django.core.validators import (  # type: ignore
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models  # type: ignore

from api_yamdb.constants import (
    EMAIL_MAX_LENGTH,
    MAX_SCORE,
    MIN_SCORE,
    NAME_MAX_LENGTH,
    ROLE_ADMIN,
    ROLE_CHOICES,
    ROLE_MAX_LENGTH,
    ROLE_MODERATOR,
    ROLE_USER,
)
from reviews.validators import (
    USERNAME_VALIDATOR,
    validate_username,
)


class BaseNameSlugModel(models.Model):
    """Абстрактная модель для категорий и жанров."""

    name = models.CharField(
        'Название',
        max_length=NAME_MAX_LENGTH,
    )
    slug = models.SlugField(
        'Идентификатор',
        unique=True
    )

    class Meta:
        abstract = True
        ordering = ('name',)

    def __str__(self):
        return self.name


class BaseReviewComment(models.Model):
    """Абстрактная модель для отзывов и комментариев."""

    text = models.TextField('Текст')
    pub_date = models.DateTimeField(
        'Дата публикации',
        auto_now_add=True,
    )

    class Meta:
        abstract = True
        ordering = ('pub_date',)

    def __str__(self):
        return self.text


class User(AbstractUser):
    username = models.CharField(
        'Имя пользователя',
        max_length=NAME_MAX_LENGTH,
        unique=True,
        validators=(
            USERNAME_VALIDATOR,
            validate_username
        ),
    )
    email = models.EmailField(
        'Электронная почта',
        max_length=EMAIL_MAX_LENGTH,
        unique=True
    )
    role = models.CharField(
        'Роль',
        max_length=ROLE_MAX_LENGTH,
        choices=ROLE_CHOICES,
        default=ROLE_USER,
    )
    bio = models.TextField('Биография', blank=True)

    @property
    def is_admin(self):
        return self.role == ROLE_ADMIN or self.is_superuser

    @property
    def is_moderator(self):
        return self.role == ROLE_MODERATOR

    class Meta(AbstractUser.Meta):
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.username


class Category(BaseNameSlugModel):

    class Meta(BaseNameSlugModel.Meta):
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'


class Genre(BaseNameSlugModel):

    class Meta(BaseNameSlugModel.Meta):
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'


class Title(models.Model):
    name = models.CharField(
        'Название',
        max_length=NAME_MAX_LENGTH
    )
    year = models.SmallIntegerField('Год выпуска')
    description = models.TextField(
        'Описание',
        blank=True
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        verbose_name='Категория',
        null=True,
        blank=True,
    )
    genre = models.ManyToManyField(
        Genre,
        verbose_name='Жанры',
        blank=True,
    )

    class Meta:
        verbose_name = 'Произведение'
        verbose_name_plural = 'Произведения'
        ordering = ('name',)
        default_related_name = 'titles'

    def clean(self):
        if self.year and self.year > date.today().year:
            raise ValidationError(
                {'year': 'Год выпуска не может быть больше текущего.'}
            )

    def __str__(self):
        return self.name


class Review(BaseReviewComment):
    title = models.ForeignKey(
        Title,
        on_delete=models.CASCADE,
        verbose_name='Произведение',
        related_name='reviews',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор',
        related_name='reviews',
    )
    score = models.PositiveSmallIntegerField(
        'Оценка',
        validators=(
            MinValueValidator(MIN_SCORE),
            MaxValueValidator(MAX_SCORE)
        ),
    )

    class Meta(BaseReviewComment.Meta):
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ('-pub_date',)
        constraints = (
            models.UniqueConstraint(
                fields=('author', 'title'),
                name='unique_review_per_title',
            ),
        )
        default_related_name = 'reviews'

    def __str__(self):
        return f'{self.title} — {self.score} ({self.author})'


class Comment(BaseReviewComment):
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        verbose_name='Отзыв',
        related_name='comments',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор',
        related_name='comments',
    )

    class Meta(BaseReviewComment.Meta):
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
