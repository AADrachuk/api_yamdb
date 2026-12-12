# Роли
ROLE_USER = 'user'
ROLE_MODERATOR = 'moderator'
ROLE_ADMIN = 'admin'


ROLE_CHOICES = (
    (ROLE_USER, 'Пользователь'),
    (ROLE_MODERATOR, 'Модератор'),
    (ROLE_ADMIN, 'Администратор'),
)

# Значения шкалы оценки
MIN_SCORE = 1
MAX_SCORE = 10

# Ограничения длин полей
EMAIL_MAX_LENGTH = 250
NAME_MAX_LENGTH = 150
ROLE_MAX_LENGTH = max(
    map(len, (ROLE_USER, ROLE_MODERATOR, ROLE_ADMIN))
)
SLUG_MAX_LENGTH = 50


# Регулярные выражения
ROUT_TITLE_ID_REGEX = r'(?P<title_id>\d+)'
ROUT_REVIEW_ID_REGEX = r'(?P<review_id>\d+)'
USERNAME_REGEX = r'^[\w.@+-]+\Z'


# Запрещенные значения
FORBIDDEN_USERNAME = 'me'


# Сообщения об ошибках
EMAIL_DUPLICATE_ERROR = 'Этот email уже занят другим пользователем.'
FORBIDDEN_USERNAME_ERROR = f'Имя "{FORBIDDEN_USERNAME}" использовать нельзя.'
ONLY_ONE_REVIEW_ERROR = 'На произведение можно оставить только один отзыв.'
SCORE_RANGE_ERROR = (
    f'Оценка должна быть от {MIN_SCORE} до {MAX_SCORE}.'
)
TOKEN_VALIDATE_ERROR = 'Неверный код подтверждения.'
VALIDATE_YEAR_ERROR = 'Год выпуска не может быть из будущего.'
USERNAME_DUPLICATE_ERROR = 'Это имя уже занято.'
