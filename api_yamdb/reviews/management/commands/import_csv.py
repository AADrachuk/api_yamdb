import csv
from pathlib import Path

from django.conf import settings  # type: ignore
from django.core.management.base import BaseCommand  # type: ignore

from reviews.models import (
    Category,
    Comment,
    Genre,
    Review,
    Title,
    User,
)

DATA_DIR = Path(settings.BASE_DIR) / 'static' / 'data'


class Command(BaseCommand):
    help = 'Наполняет БД данными из csv-файлов из static/data'

    def handle(self, *args, **options):
        imports = {
            (self.import_users),
            (self.import_categories),
            (self.import_genres),
            (self.import_titles),
            (self.import_genre_title),
            (self.import_reviews),
            (self.import_comments),
        }
        for filename, import_func in imports:
            import_func()
            self.stdout.write(f'{filename} импортирован')
        self.stdout.write(self.style.SUCCESS('Импорт данных завершён'))

    def read(self, filename):
        with open(DATA_DIR / filename, encoding='utf-8') as file:
            return list(csv.DictReader(file))

    def import_users(self):
        for row in self.read('users.csv'):
            User.objects.get_or_create(
                id=row['id'],
                defaults={
                    'username': row['username'],
                    'email': row['email'],
                    'role': row.get('role', 'user'),
                    'bio': row.get('bio', ''),
                    'first_name': row.get('first_name', ''),
                    'last_name': row.get('last_name', ''),
                },
            )

    def import_categories(self):
        for row in self.read('category.csv'):
            Category.objects.get_or_create(
                id=row['id'],
                defaults={'name': row['name'], 'slug': row['slug']},
            )

    def import_genres(self):
        for row in self.read('genre.csv'):
            Genre.objects.get_or_create(
                id=row['id'],
                defaults={'name': row['name'], 'slug': row['slug']},
            )

    def import_titles(self):
        for row in self.read('titles.csv'):
            Title.objects.get_or_create(
                id=row['id'],
                defaults={
                    'name': row['name'],
                    'year': row['year'],
                    'category_id': row['category'],
                },
            )

    def import_genre_title(self):
        for row in self.read('genre_title.csv'):
            title = Title.objects.get(id=row['title_id'])
            title.genre.add(row['genre_id'])

    def import_reviews(self):
        for row in self.read('review.csv'):
            Review.objects.get_or_create(
                id=row['id'],
                defaults={
                    'title_id': row['title_id'],
                    'author_id': row['author'],
                    'text': row['text'],
                    'score': row['score'],
                    'pub_date': row['pub_date'],
                },
            )

    def import_comments(self):
        for row in self.read('comments.csv'):
            Comment.objects.get_or_create(
                id=row['id'],
                defaults={
                    'review_id': row['review_id'],
                    'author_id': row['author'],
                    'text': row['text'],
                    'pub_date': row['pub_date'],
                },
            )
