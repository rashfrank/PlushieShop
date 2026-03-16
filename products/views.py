from django.shortcuts import render, redirect
from django.core.paginator import Paginator
from mongo.product_service import get_all_products, get_product_by_id, get_related_products

ITEMS_PER_PAGE = 9


def get_cart(request):
    return request.session.get("cart", {})


def save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def build_cart_items(cart):
    items = []
    subtotal = 0
    for product_id, quantity in cart.items():
        product = get_product_by_id(product_id)
        if product:
            item_total = product["price"] * quantity
            subtotal += item_total
            items.append({
                "id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "image": product["image"],
                "game": product["game"],
                "material": product["material"],
                "size": product["size"],
                "quantity": quantity,
                "item_total": item_total,
            })
    shipping = 8 if items else 0
    discount = 5 if subtotal >= 50 else 0
    total = subtotal + shipping - discount
    return {
        "items": items,
        "subtotal": subtotal,
        "shipping": shipping,
        "discount": discount,
        "total": total,
        "items_count": sum(item["quantity"] for item in items),
    }


def build_pagination_range(current_page, total_pages):
    if total_pages <= 7:
        return list(range(1, total_pages + 1))
    if current_page <= 4:
        return list(range(1, 6)) + ['...', total_pages]
    if current_page >= total_pages - 3:
        return [1, '...'] + list(range(total_pages - 4, total_pages + 1))
    return [1, '...'] + list(range(current_page - 1, current_page + 2)) + ['...', total_pages]


def home_page(request):
    return render(request, "index.html")


def catalog_page(request):
    all_products = get_all_products()
    search_query = request.GET.get("q", "").strip()
    selected_games = request.GET.getlist("game")
    selected_statuses = request.GET.getlist("status")
    price_min = request.GET.get("price_min", "").strip()
    price_max = request.GET.get("price_max", "").strip()
    sort = request.GET.get("sort", "featured")
    current_page = int(request.GET.get("page", 1))

    all_games = sorted(set(p["game"] for p in all_products if p.get("game")))

    products = all_products
    if search_query:
        ql = search_query.lower()
        products = [p for p in products if ql in p["name"].lower() or ql in p.get("game", "").lower()]
    if selected_games:
        products = [p for p in products if p.get("game") in selected_games]
    if selected_statuses:
        products = [p for p in products if p.get("status") in selected_statuses]
    if price_min:
        try:
            products = [p for p in products if p["price"] >= float(price_min)]
        except ValueError:
            pass
    if price_max:
        try:
            products = [p for p in products if p["price"] <= float(price_max)]
        except ValueError:
            pass

    if sort == "price_asc":
        products = sorted(products, key=lambda p: p["price"])
    elif sort == "price_desc":
        products = sorted(products, key=lambda p: p["price"], reverse=True)
    elif sort == "newest":
        products = list(reversed(products))

    total_count = len(products)
    paginator = Paginator(products, ITEMS_PER_PAGE)
    page_obj = paginator.get_page(current_page)
    total_pages = paginator.num_pages
    page_range = build_pagination_range(current_page, total_pages)

    params = request.GET.copy()
    params.pop("page", None)
    pagination_base = params.urlencode()

    context = {
        "products": page_obj.object_list,
        "search_query": search_query,
        "all_games": all_games,
        "selected_games": selected_games,
        "selected_statuses": selected_statuses,
        "price_min": price_min,
        "price_max": price_max,
        "sort": sort,
        "total_count": total_count,
        "current_page": current_page,
        "total_pages": total_pages,
        "page_range": page_range,
        "pagination_base": pagination_base,
    }
    return render(request, "catalog.html", context)


def product_page(request, product_id):
    product = get_product_by_id(product_id)
    if product is None:
        return render(request, "not-found.html", status=404)
    related_products = get_related_products(product_id)
    return render(request, "product.html", {"product": product, "related_products": related_products})


def cart_page(request):
    cart = get_cart(request)
    cart_data = build_cart_items(cart)
    return render(request, "cart.html", cart_data)


def add_to_cart(request, product_id):
    if request.method == "POST":
        cart = get_cart(request)
        cart[product_id] = cart.get(product_id, 0) + 1
        save_cart(request, cart)
    return redirect("/cart/")


def update_cart(request, product_id):
    if request.method == "POST":
        cart = get_cart(request)
        try:
            quantity = int(request.POST.get("quantity", "1"))
        except ValueError:
            quantity = 1
        if quantity <= 0:
            cart.pop(product_id, None)
        else:
            cart[product_id] = quantity
        save_cart(request, cart)
    return redirect("/cart/")


def remove_from_cart(request, product_id):
    if request.method == "POST":
        cart = get_cart(request)
        cart.pop(product_id, None)
        save_cart(request, cart)
    return redirect("/cart/")


def checkout_page(request):
    cart = get_cart(request)
    cart_data = build_cart_items(cart)
    if not cart_data["items"]:
        return redirect("/cart/")
    if request.method == "POST":
        if request.user.is_authenticated:
            from orders.models import Order
            Order.objects.create(user=request.user, total_price=cart_data["total"])
        save_cart(request, {})
        return redirect("/checkout/success/")
    return render(request, "checkout.html", cart_data)


def checkout_success_page(request):
    return render(request, "checkout_success.html")
