from django.shortcuts import render
from rest_framework import filters, pagination, permissions, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Author, Book


class AuthorSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Author
        fields = ["url", "name", "born"]


class BookSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Book
        fields = ["url", "title", "author", "binding", "price", "published", "in_stock", "summary"]


class BookViewSet(viewsets.ModelViewSet):
    """
    The books of the shop.

    Use `search` for words in the title. A price has the form `12.50`, see [the currency](https://example.com).
    """

    queryset = Book.objects.select_related("author").order_by("title")
    serializer_class = BookSerializer
    filterset_fields = ["binding", "in_stock"]
    search_fields = ["title"]
    ordering_fields = ["title", "price", "published"]

    def get_view_description(self, html: bool = False):
        text = super().get_view_description(html=False)
        if not html:
            return text
        # What REST framework makes with the package "markdown"
        return markdown(text)

    @action(detail=False)
    def recent(self, request) -> Response:
        """The last three."""
        return Response(self.get_serializer(self.get_queryset().order_by("-published")[:3], many=True).data)

    @action(detail=True, methods=["get", "post"])
    def reserve(self, request, pk=None) -> Response:
        return Response({"reserved": request.method == "POST"})


class ByNumber(pagination.CursorPagination):
    page_size = 2
    ordering = "id"


class AuthorViewSet(viewsets.ModelViewSet):
    """People who write."""

    queryset = Author.objects.order_by("id")
    serializer_class = AuthorSerializer
    pagination_class = ByNumber
    filter_backends = [filters.SearchFilter]


class AddressSerializer(serializers.Serializer):
    street = serializers.CharField()
    country = serializers.ChoiceField(choices=["Japan", "Norway"], allow_null=True)


class OrderSerializer(serializers.Serializer):
    """Every kind of field."""

    email = serializers.EmailField(help_text="For the receipt", style={"placeholder": "you@example.com"})
    password = serializers.CharField(style={"input_type": "password"})
    copies = serializers.IntegerField(min_value=1, initial=1)
    deliver_on = serializers.DateTimeField(required=False)
    wrapping = serializers.ChoiceField(choices=["none", "paper", "box"], style={"base_template": "radio.html"})
    speed = serializers.ChoiceField(choices=["slow", "fast"], style={"base_template": "radio.html", "inline": True})
    extras = serializers.MultipleChoiceField(
        choices=["bookmark", "card"], style={"base_template": "checkbox_multiple.html"}
    )
    topics = serializers.MultipleChoiceField(choices=["art", "history", "science"])
    message = serializers.CharField(style={"base_template": "textarea.html", "rows": 3})
    photo = serializers.FileField(required=False)
    newsletter = serializers.BooleanField(help_text="Once a month")
    address = AddressSerializer()
    tags = serializers.ListField(child=serializers.CharField(), required=False)
    options = serializers.DictField(required=False)

    def create(self, data):
        return data


class OrderView(APIView):
    """An order, to see every kind of field."""

    permission_classes = [permissions.AllowAny]

    def get_serializer(self, *args, **kwargs) -> OrderSerializer:
        return OrderSerializer(*args, **kwargs)

    def get(self, request) -> Response:
        nested = {"id": 7, "paid": True, "total": 21.5, "note": None, "items": [{"title": "Frankenstein", "copies": 2}]}
        return Response(nested)

    def post(self, request) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data, status=201)


def own_page(request):
    """A page of the project with forms of REST framework."""
    return render(request, "demo/form.html", {"serializer": OrderSerializer()})


def markdown(text: str) -> str:
    from django.utils.safestring import mark_safe

    paragraphs = text.replace("`search`", "<code>search</code>").replace("`12.50`", "<code>12.50</code>")
    paragraphs = paragraphs.replace(
        "[the currency](https://example.com)", '<a href="https://example.com">the currency</a>'
    )
    return mark_safe("".join(f"<p>{part}</p>" for part in paragraphs.split("\n\n")))
