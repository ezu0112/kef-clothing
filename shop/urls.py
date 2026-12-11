from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

app_name = "shop"

urlpatterns = [
    # НҮҮР ХУУДАС
    path("", views.home, name="home"),

    # БҮТЭЭГДЭХҮҮНИЙ ЖАГСААЛТ
    path("products/", views.products, name="products"),

    # БҮТЭЭГДЭХҮҮНИЙ ДЭЛГЭРЭНГҮЙ
    path(
        "products/<int:product_id>/",
        views.product_detail,
        name="product_detail"
    ),

    # АНГИЛАЛ
    path(
        "category/<slug:slug>/",
        views.category_detail,
        name="category_detail"
    ),

    # БУСАД ХУУДАС
    path("videos/", views.videos, name="videos"),
    path("articles/", views.articles, name="articles"),
    path("about/", views.about, name="about"),
    path("faq/", views.faq, name="faq"),

    # ХАЙЛТ
    path(
        "api/search/",
        views.search_products,
        name="search_products"
    ),

    # САГС
    path("shopping-cart/", views.cart, name="cart"),

    # НЭВТРЭХ
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(
            template_name="shop/login.html",
            next_page="shop:account",
            redirect_authenticated_user=True,
            extra_context={"hide_banner": True}
        ),
        name="login"
    ),

    # ГАРАХ
    path(
        "accounts/logout/",
        auth_views.LogoutView.as_view(
            next_page="shop:home"
        ),
        name="logout"
    ),

    # БҮРТГҮҮЛЭХ
    path(
        "accounts/register/",
        views.register,
        name="register"
    ),

    # ХЭРЭГЛЭГЧИЙН БҮРТГЭЛ
    path("accounts/", views.account, name="account"),

    # ЗАХИАЛГА
    path("checkout/", views.checkout, name="checkout"),


    # ==========================================
    # CRUD - БҮТЭЭГДЭХҮҮН УДИРДАХ
    # ==========================================

    # READ - Бүтээгдэхүүний жагсаалт
    path(
        "manage/products/",
        views.ProductManageListView.as_view(),
        name="product_manage"
    ),

    # CREATE - Бүтээгдэхүүн нэмэх
    path(
        "manage/products/add/",
        views.ProductCreateView.as_view(),
        name="product_create"
    ),

    # UPDATE - Бүтээгдэхүүн засах
    path(
        "manage/products/<int:pk>/edit/",
        views.ProductUpdateView.as_view(),
        name="product_update"
    ),

    # DELETE - Бүтээгдэхүүн устгах
    path(
        "manage/products/<int:pk>/delete/",
        views.ProductDeleteView.as_view(),
        name="product_delete"
    ),
]