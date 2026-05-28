from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path('listings/new',views.listings,name="listings"),
    path('listings/watchlist',views.watchlist,name="watchlist"),
    path('listings/categories',views.category_view,name='category'),
    path('listings/category/<str:cat_name>',views.category_view,name='category_name'),
    path('api/listings/category/<str:name>',views.filter_listings,name='filter_listing'),
    path('listings/<int:id>',views.listing_detail, name='listing_detail'),
    path('api/watchlist/count/', views.watchlist_count, name='watchlist_count'),
]
