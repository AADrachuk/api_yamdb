from django.core.exceptions import ValidationError  # type: ignore
from django.core.validators import RegexValidator  # type: ignore

from api_yamdb.constants import (
    FORBIDDEN_USERNAME,
    FORBIDDEN_USERNAME_ERROR,
    USERNAME_REGEX,
)

USERNAME_VALIDATOR = RegexValidator(
    regex=USERNAME_REGEX,
    message=(
        'Имя пользователя может содержать только буквы, цифры и знаки'
    )
)


def validate_username(value):
    if value == FORBIDDEN_USERNAME:
        raise ValidationError(FORBIDDEN_USERNAME_ERROR)
