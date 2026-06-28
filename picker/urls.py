from django.urls import path

from picker import views

urlpatterns = [
    path("health/", views.health_view, name="health"),
    path("", views.home_view, name="home"),
    path("catalog/", views.catalog_view, name="catalog"),
    path("product/<slug:slug>/", views.product_detail_view, name="product-detail"),
    path("quiz/", views.quiz_view, name="quiz"),
    path("results/", views.empty_results_view, name="results-empty"),
    path("results/<int:submission_id>/", views.results_view, name="results"),
]
