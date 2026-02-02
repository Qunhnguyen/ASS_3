from django.urls import path
from catalog import views

urlpatterns = [
    path('books', views.BookListView.as_view()),
    path('books/<int:book_id>', views.BookDetailView.as_view()),
    path('books/stock', views.BookStockUpdateView.as_view()),
    path('books/<int:book_id>/reviews', views.BookReviewListCreateView.as_view()),
    path('reviews/<int:review_id>/approve', views.ReviewApproveView.as_view()),
    path('categories', views.CategoryListView.as_view()),
    path('tags', views.TagListView.as_view()),
]
