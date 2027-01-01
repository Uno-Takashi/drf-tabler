from demo.api import AuthorViewSet, BookViewSet, OrderView, own_page
from django.urls import include, path
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("books", BookViewSet)
router.register("authors", AuthorViewSet)

urlpatterns = [
    path("order/", OrderView.as_view(), name="order"),
    path("own-page/", own_page),
    path("session/", include("rest_framework.urls")),
    path("", include(router.urls)),
]
