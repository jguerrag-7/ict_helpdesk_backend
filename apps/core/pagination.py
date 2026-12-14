from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """Paginación común para los listados de la API."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
