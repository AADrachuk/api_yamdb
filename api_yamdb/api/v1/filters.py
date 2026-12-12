import django_filters  # type: ignore

from reviews.models import Title


class TitleFilterSet(django_filters.FilterSet):
    category = django_filters.CharFilter(
        field_name='category__slug'
    )
    genre = django_filters.CharFilter(
        field_name='genre__slug',
        method='filter_genre',
    )
    name = django_filters.CharFilter(
        field_name='name',
        lookup_expr='icontains'
    )

    class Meta:
        model = Title
        fields = ('category', 'genre', 'name', 'year')

    def filter_genre(self, queryset, name, value):
        return queryset.filter(genre__slug=value).distinct()
