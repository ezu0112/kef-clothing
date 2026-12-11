from django.shortcuts import render, get_object_or_404
from django.http import Http404
from django.http import JsonResponse
from django.templatetags.static import static
from django.urls import reverse
from django.shortcuts import redirect
from django.contrib.auth import login as auth_login
from django.contrib.auth.forms import UserCreationForm
from .models import Category, Product
from .recommendation import recommend_products
import logging
from django.db import IntegrityError, transaction
from django.db.models import Q, F
from django.templatetags.static import static
from django.conf import settings
logger = logging.getLogger(__name__)
from django.views.generic import (
    ListView,
    CreateView,
    UpdateView,
    DeleteView
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    UserPassesTestMixin
)

from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models.deletion import ProtectedError
from .forms import ProductForm

# НҮҮР ХУУДАС
def home(request):

    items, categories = get_catalog()

    featured_products = [
        item for item in items
        if item['featured']
    ]

    sale_products = [
        item for item in items
        if item['old_price']
        and item['old_price'] > item['price']
    ]

    latest_products = [
        item for item in items
        if item['is_new']
    ]

    return render(request, "shop/home.html", {
        'featured_products': featured_products,
        'sale_products': sale_products,
        'latest_products': latest_products,
    })

# БИЧЛЭГ
def videos(request):
    return render(request, "shop/videos.html")


# НИЙТЛЭЛ
def articles(request):
    return render(request, "shop/articles.html")


# БИДНИЙ ТУХАЙ
def about(request):
    return render(request, "shop/about.html")


# БАРААНЫ НЭГДСЭН МЭДЭЭЛЭЛ
def legacy_catalog():
    # Нэр, үнэ, зургийн нэр, ангилал,
    # дууссан, онцлох, бестселлер, хуучин үнэ
    product_data = [
        (
            "Off shoulder top", 60000, "suuld1",
            "top", False, False, False, 0
        ),
        (
            "Off shoulder top", 60000, "suuld2",
            "top", False, False, False, 0
        ),
        (
            "One shoulder top", 60000, "suuld3",
            "top", False, True, False, 0
        ),
        (
            "One shoulder top", 60000, "suuld4",
            "top", False, False, False, 0
        ),
        (
            "One shoulder top", 60000, "suuld5",
            "top", False, False, False, 0
        ),
        (
            "Cute off shoulder top", 60000, "suuld6",
            "top", False, True, False, 0
        ),
        (
            "Cute off shoulder top", 60000, "suuld7",
            "top", False, True, False, 0
        ),
        (
            "Cute off shoulder top", 60000, "suuld8",
            "top", False, True, False, 0
        ),
        (
            "Cute off shoulder top", 60000, "ontsloh5",
            "top", False, True, False, 0
        ),
        (
            "BASIC ZIPPED TOP /хар/", 65000, "baraa10",
            "basics", True, False, False, 0
        ),
        (
            "BASIC ZIPPED TOP /хөх/", 65000, "baraa11",
            "basics", False, False, True, 0
        ),
        (
            "S BASIC LONG SLEEVE TOP /хар/", 55000, "baraa12",
            "basics", True, False, False, 0
        ),
        (
            "S BASIC LONG SLEEVE TOP", 55000, "baraa13",
            "basics", True, False, False, 0
        ),
        (
            "S BASIC LONG SLEEVE TOP /хөх/", 55000, "ontsloh6",
            "basics", True, True, False, 0
        ),
        (
            "S BASIC MIDI SLEEVE TOP /хар/", 55000, "baraa15",
            "basics", False, False, True, 0
        ),
        (
            "S BASIC MIDI SLEEVE TOP", 55000, "baraa16",
            "basics", False, False, False, 0
        ),
        (
            "S BASIC TEE", 50000, "ontsloh7",
            "basics", False, True, False, 0
        ),
        (
            "S BASIC TEE", 50000, "ontsloh8",
            "basics", False, True, False, 0
        ),
        (
            "Puff sleeve square neck top", 38500, "hymdral1",
            "top", False, False, False, 55000
        ),
        (
            "Puff sleeve square neck top", 38500, "hymdral2",
            "top", False, False, False, 55000
        ),
        (
            "Lace midi dress", 55000, "hymdral3",
            "dress", False, False, False, 110000
        ),
        (
            "Midi sleeve polo shirt", 52500, "hymdral4",
            "shirt", False, False, False, 75000
        ),
        (
            "Midi sleeve polo shirt", 52500, "hymdral5",
            "shirt", False, False, False, 75000
        ),
        (
            "Midi sleeve polo shirt", 52500, "hymdral6",
            "shirt", False, False, False, 75000
        ),
        (
            "Short leather jacket", 132300, "hymdral7",
            "jacket", False, False, False, 189000
        ),
        (
            "Long leather jacket", 146300, "hymdral8",
            "jacket", False, False, False, 209000
        ),
    ]

    categories = [
        ("", "Бүгд"),
        ("outlet", "Outlet"),
        ("pants", "Pants"),
        ("sweatshirt", "Sweatshirt"),
        ("gift-box", "Gift Box"),
        ("basics", "BASICS by Kef"),
        ("shirt", "Shirt"),
        ("skirt", "Skirt"),
        ("jacket", "Bomber & Jacket"),
        ("gift-card", "Gift Card"),
        ("top", "Top"),
        ("dress", "Dress"),
        ("bodysuit", "Bodysuit"),
    ]

    items = []

    for index, data in enumerate(product_data, start=1):
        (
            name,
            price,
            image_name,
            category,
            sold_out,
            featured,
            bestseller,
            old_price,
        ) = data

        # suuld1 -> suuld1-1
        # baraa10 -> baraa10-10
        number = "".join(
            character
            for character in image_name
            if character.isdigit()
        )

        discount = 0

        if old_price:
            discount = round(
                (old_price - price) / old_price * 100
            )

        items.append({
            "id": index,
            "name": name,
            "price": price,
            "price_text": f"{price:,}₮",
            "old_price": old_price,
            "old_price_text": f"{old_price:,}₮",
            "discount": discount,
            "image": f"shop/images/{image_name}.jpg",
            "hover_image": (
                f"shop/images/{image_name}-{number}.jpg"
            ),
            "category": category,
            "sold_out": sold_out,
            "featured": featured,
            "bestseller": bestseller,
        })

    return items, categories

def product_image_url(image):
    if not image:
        return ""

    filename = image.name.split("/")[-1]

    if (settings.BASE_DIR / "shop" / "static" / "shop" / "images" / filename).exists():
        return static(f"shop/images/{filename}")

    return image.url

def get_catalog(products=None):

    if products is None:

        products = Product.objects.filter(
            is_active=True
        ).select_related('category').order_by('id')
    categories = [('', 'Бүгд')]

    categories += list(
        Category.objects.values_list('slug', 'name')
    )

    items = []

    for product in products:

        discount = 0

        if product.old_price and product.old_price > product.price:
            discount = round(
                (product.old_price - product.price)
                / product.old_price * 100
            )

        image_url = (
            product.image.url if product.image else ''
        )

        hover_url = (
            product.hover_image.url
            if product.hover_image
            else image_url
        )

        items.append({
            'id': product.id,
            'slug': product.slug,
            'name': product.name,
            'description': product.description,

            'price': product.price,
            'price_text': f'{product.price:,.0f}₮',

            'old_price': product.old_price,
            'old_price_text': (
                f'{product.old_price:,.0f}₮'
                if product.old_price else ''
            ),

            'discount': discount,

            'image': product_image_url(product.image),
            'hover_image': product_image_url(
                product.hover_image or product.image
            ),

            'category': product.category.slug,

            'sold_out': product.stock == 0,
            'featured': product.is_featured,
            'is_new': product.is_new,

            'bestseller': product.is_bestseller,

            'sizes': product.sizes.split(','),
        })

    return items, categories



# БҮТЭЭГДЭХҮҮНИЙ ЖАГСААЛТ
def products(request):

    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    sort = request.GET.get("sort", "newest")

    min_price = request.GET.get("min_price", "")
    max_price = request.GET.get("max_price", "")

    sale_only = request.GET.get("sale") == "1"
    featured_only = request.GET.get("featured") == "1"
    bestseller_only = request.GET.get("bestseller") == "1"

    # Database-аас бүтээгдэхүүн авах
    queryset = Product.objects.filter(
        is_active=True
    ).select_related("category")

    categories = [("", "Бүгд")]

    categories += list(
        Category.objects.values_list("slug", "name")
    )

    valid_categories = {
        value for value, label in categories
    }

    if category not in valid_categories:
        category = ""

    # Ангиллаар шүүх
    if category == "outlet":

        queryset = queryset.filter(
            old_price__gt=F("price")
        )

    elif category:

        queryset = queryset.filter(
            category__slug=category
        )

    # Нэр, тайлбар, өнгөөр хайх
    if query:

        queryset = queryset.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(color__icontains=query) |
            Q(category__name__icontains=query)
        )

    # Хямдралтай бүтээгдэхүүн
    if sale_only:

        queryset = queryset.filter(
            old_price__gt=F("price")
        )

    # Онцлох бүтээгдэхүүн
    if featured_only:

        queryset = queryset.filter(
            is_featured=True
        )

    # Доод үнэ
    if min_price:

        try:
            queryset = queryset.filter(
                price__gte=int(min_price)
            )
        except ValueError:
            min_price = ""

    # Дээд үнэ
    if max_price:

        try:
            queryset = queryset.filter(
                price__lte=int(max_price)
            )
        except ValueError:
            max_price = ""

    # Эрэмбэлэх
    sort_options = {
        "newest": "-created_at",
        "oldest": "created_at",
        "az": "name",
        "za": "-name",
        "price_asc": "price",
        "price_desc": "-price",
    }

    queryset = queryset.order_by(
        sort_options.get(sort, "-created_at")
    )

    # HTML-д дамжуулах бүтэц
    items, categories = get_catalog(queryset)

    # Bestseller шүүлт
    if bestseller_only:

        items = [
            item for item in items
            if item["bestseller"]
        ]

    category_name = dict(categories).get(
        category, "Бүгд"
    )

    if category:
        page_heading = category_name
    else:
        page_heading = "Бүх бүтээгдэхүүн"

    # Ангиллын холбоосууд
    category_links = []

    for value, label in categories:

        params = request.GET.copy()

        params["category"] = value
        params.pop("page", None)

        category_links.append({
            "label": label,
            "url": "?" + params.urlencode(),
            "active": value == category,
        })

    return render(request, "shop/products.html", {
        "products": items,
        "category_links": category_links,
        "category": category,
        "page_heading": page_heading,
        "query": query,
        "sort": sort,
        "sale_only": sale_only,
        "featured_only": featured_only,
        "bestseller_only": bestseller_only,
        "min_price": min_price,
        "max_price": max_price,
        "result_count": len(items),
    })

# БАРААНЫ ДЭЛГЭРЭНГҮЙ
def product_detail(request, product_id):

    # Бүтээгдэхүүнийг database-аас авах
    db_product = get_object_or_404(
        Product,
        pk=product_id,
        is_active=True
    )

    items, categories = get_catalog()

    product = next(
        item for item in items
        if item["id"] == db_product.id
    )

    sizes = product["sizes"]

    is_polo = "polo shirt" in product["name"].lower()

    related_products = []

    ai_success = False
    ai_error = False
    # AI RECOMMENDATION
    try:

        recommendations = recommend_products(
            product_id,
            limit=8
        )

        # Бүтээгдэхүүнийг ID-аар олох
        product_map = {
            item["id"]: item
            for item in items
        }

        for recommendation in recommendations:

            recommended_id = recommendation["product_id"]

            if recommended_id in product_map:

                recommended_item = product_map[
                    recommended_id
                ].copy()

                recommended_item["ai_score"] = (
                    recommendation["score"]
                )

                recommended_item["ai_percent"] = round(
                    recommendation["score"] * 100,
                    1
                )

                related_products.append(
                    recommended_item
                )

        ai_success = bool(related_products)

    except Exception:

        ai_error = True

        logger.exception("AI recommendation error")

    # AI ажиллахгүй эсвэл үр дүнгүй үед
    # ижил ангиллын бүтээгдэхүүн санал болгоно
    if not related_products:

        related_products = [
            item for item in items
            if item["id"] != product_id
            and item["category"] == product["category"]
            and not item["sold_out"]
        ][:8]

    return render(
        request,
        "shop/product_detail.html",
        {
            "product": product,
            "sizes": sizes,
            "is_polo": is_polo,
            "related_products": related_products,
            "is_product_detail": True,
            "ai_success": ai_success,
            "ai_error": ai_error,
        }
    )

# HEADER-ИЙН ШУУД ХАЙЛТ
def search_products(request):
    query = request.GET.get("q", "").strip().casefold()
    items, categories = get_catalog()

    matches = []

    if query:
        for item in items:
            if query in item["name"].casefold():
                matches.append({
                    "name": item["name"],
                    "price": item["price_text"],
                    "image": item["image"],
                    "url": reverse(
                        "shop:product_detail",
                        args=[item["id"]]
                    ),
                })

    return JsonResponse({
        "products": matches[:6],
    })


# САГСНЫ ХУУДАС
def cart(request):
    return render(request, "shop/cart.html", {
        "hide_banner": True,
    })


# БҮРТГҮҮЛЭХ
def register(request):
    if request.user.is_authenticated:
        return redirect("shop:account")

    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    user = form.save()
            except IntegrityError:
                logger.exception("Registration integrity error")
                form.add_error(
                    "username",
                    "Бүртгэхэд алдаа гарлаа. Нэвтрэх нэр давхардсан байж болзошгүй."
                )
            else:
                auth_login(
                    request,
                    user,
                    backend="django.contrib.auth.backends.ModelBackend"
                )
                return redirect("shop:account")
    else:
        form = UserCreationForm()

    form.fields["username"].label = "Нэвтрэх нэр"
    form.fields["password1"].label = "Нууц үг"
    form.fields["password2"].label = "Нууц үг давтах"

    return render(request, "shop/register.html", {
        "form": form,
        "hide_banner": True,
    })


# ХЭРЭГЛЭГЧИЙН ХЭСЭГ
@login_required(login_url='shop:login')
def account(request):
    return render(request, 'shop/account.html')


def checkout(request):
    return render(request, "shop/checkout.html", {
        "hide_banner": True,
    })

def faq(request):
    return render(request, "shop/faq.html", {
        "hide_banner": True,
    })

def custom_404(request, exception):
    return render(
        request,
        "shop/404.html",
        {"hide_banner": True},
        status=404
    )


def category_detail(request, slug):

    category = get_object_or_404(
        Category,
        slug=slug
    )

    url = reverse("shop:products")

    return redirect(
        f"{url}?category={category.slug}"
    )

# БҮТЭЭГДЭХҮҮН УДИРДАХ ЭРХ
class StaffRequiredMixin(
    LoginRequiredMixin,
    UserPassesTestMixin
):

    def test_func(self):
        return self.request.user.is_staff


# READ - БҮТЭЭГДЭХҮҮНИЙ ЖАГСААЛТ
class ProductManageListView(
    StaffRequiredMixin,
    ListView
):

    model = Product
    template_name = 'shop/product_manage.html'
    context_object_name = 'products'

    ordering = ['-created_at']

    def get_queryset(self):
        return Product.objects.select_related(
            'category'
        ).order_by('-created_at')


# CREATE - БҮТЭЭГДЭХҮҮН НЭМЭХ
class ProductCreateView(
    StaffRequiredMixin,
    CreateView
):

    model = Product
    form_class = ProductForm
    template_name = 'shop/product_form.html'

    success_url = reverse_lazy('shop:product_manage')

    def form_valid(self, form):

        response = super().form_valid(form)

        messages.success(
            self.request,
            'Бүтээгдэхүүн амжилттай нэмэгдлээ.'
        )

        return response


# UPDATE - БҮТЭЭГДЭХҮҮН ЗАСАХ
class ProductUpdateView(
    StaffRequiredMixin,
    UpdateView
):

    model = Product
    form_class = ProductForm
    template_name = 'shop/product_form.html'

    success_url = reverse_lazy('shop:product_manage')

    def form_valid(self, form):

        response = super().form_valid(form)

        messages.success(
            self.request,
            'Бүтээгдэхүүний мэдээлэл шинэчлэгдлээ.'
        )

        return response


# DELETE - БҮТЭЭГДЭХҮҮН УСТГАХ
class ProductDeleteView(
    StaffRequiredMixin,
    DeleteView
):

    model = Product
    template_name = 'shop/product_confirm_delete.html'

    success_url = reverse_lazy('shop:product_manage')

    def form_valid(self, form):

        try:
            response = super().form_valid(form)

            messages.success(
                self.request,
                'Бүтээгдэхүүн амжилттай устгагдлаа.'
            )

            return response

        except ProtectedError:

            messages.error(
                self.request,
                'Захиалгад бүртгэгдсэн бүтээгдэхүүнийг устгах боломжгүй.'
            )

            return redirect('shop:account')

