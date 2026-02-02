import time
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.http import require_http_methods

from store.utils import login_required, require_role
from store.services.accounts import authenticate_user, create_user, get_user_roles, ROLE_ADMIN, ROLE_CUSTOMER, ROLE_INVENTORY
from store.services.catalog import CatalogService
from store.services.cart import CartService
from store.services.orders import OrdersUiService
from store.services.notifications import NotificationsService
from store.services.support import SupportService
from store.services.admin import AdminUiService
from store.services.inventory import InventoryUiService
from inventory.services import InventoryStaffService
from store.services.shipping import ShippingUiService
from store.services.payments import PaymentsUiService
from store.services.reviews import ReviewsUiService

from accounts.models import Address
from cart.models import WishlistItem, Wishlist


catalog_service = CatalogService()
cart_service = CartService()
orders_service = OrdersUiService()
notifications_service = NotificationsService()
support_service = SupportService()
admin_service = AdminUiService()
inventory_service = InventoryUiService()
shipping_service = ShippingUiService()
payments_ui_service = PaymentsUiService()
reviews_ui_service = ReviewsUiService()


def route_context(request):
    cart_count = 0
    if request.current_user:
        cart = cart_service.get_cart(request.current_user)
        cart_count = cart_service.list_items(cart).count()
    return {'cart_count': cart_count}


def forbidden(request):
    return render(request, 'pages/forbidden.html', route_context(request))


def home(request):
    featured = catalog_service.get_featured()
    return render(request, 'pages/home.html', {**route_context(request), 'featured': featured})


def books_list(request):
    page = request.GET.get('page', 1)
    keyword = request.GET.get('keyword')
    category_id = request.GET.get('categoryId')
    tag_id = request.GET.get('tagId')
    min_price = request.GET.get('minPrice')
    max_price = request.GET.get('maxPrice')
    sort = request.GET.get('sort')
    books_page = catalog_service.list_books(keyword, category_id, tag_id, min_price, max_price, sort, page=page)
    categories = catalog_service.list_categories()
    tags = catalog_service.list_tags()
    context = {
        **route_context(request),
        'books_page': books_page,
        'categories': categories,
        'tags': tags,
        'filters': request.GET,
        'base_query': request.GET.urlencode(),
    }
    if request.headers.get('HX-Request'):
        return render(request, 'pages/partials/books_grid.html', context)
    return render(request, 'pages/books_list.html', context)


def book_detail(request, book_id):
    book = catalog_service.get_book(book_id)
    if not book:
        return redirect('/books')
    reviews = reviews_ui_service.list_reviews(book_id)
    can_review = request.current_user and reviews_ui_service.can_review(request.current_user, book_id)
    return render(request, 'pages/book_detail.html', {**route_context(request), 'book': book, 'reviews': reviews, 'can_review': can_review})


@login_required
def submit_review(request, book_id):
    if request.method != 'POST':
        return redirect(f'/books/{book_id}')
    if not reviews_ui_service.can_review(request.current_user, book_id):
        messages.error(request, 'You must purchase before review')
        return redirect(f'/books/{book_id}')
    content = request.POST.get('content')
    stars = int(request.POST.get('stars', 0))
    if stars < 1 or stars > 5:
        messages.error(request, 'Stars must be 1-5')
        return redirect(f'/books/{book_id}')
    reviews_ui_service.create_review(request.current_user, book_id, content, stars)
    messages.success(request, 'Review submitted for approval')
    return redirect(f'/books/{book_id}')


@require_http_methods(["POST"])
@login_required
def add_to_cart(request, book_edition_id):
    qty = int(request.POST.get('qty', 1))
    if qty <= 0:
        messages.error(request, 'Quantity must be greater than 0')
        return redirect('/cart')
    cart_service.add_item(request.current_user, book_edition_id, qty)
    messages.success(request, 'Added to cart')
    return redirect('/cart')


@require_http_methods(["GET"])
@login_required
def cart_view(request):
    cart = cart_service.get_cart(request.current_user)
    items = cart_service.list_items(cart)
    return render(request, 'pages/cart.html', {**route_context(request), 'cart': cart, 'items': items})


@require_http_methods(["POST"])
@login_required
def cart_update_qty(request, item_id):
    qty = int(request.POST.get('qty', 1))
    if qty <= 0:
        messages.error(request, 'Quantity must be greater than 0')
        cart = cart_service.get_cart(request.current_user)
        items = cart_service.list_items(cart)
        return render(request, 'pages/partials/cart_items.html', {**route_context(request), 'cart': cart, 'items': items})
    cart_service.update_qty(item_id, qty)
    cart = cart_service.get_cart(request.current_user)
    items = cart_service.list_items(cart)
    return render(request, 'pages/partials/cart_items.html', {**route_context(request), 'cart': cart, 'items': items})


@require_http_methods(["POST"])
@login_required
def cart_remove(request, item_id):
    cart_service.remove_item(item_id)
    cart = cart_service.get_cart(request.current_user)
    items = cart_service.list_items(cart)
    return render(request, 'pages/partials/cart_items.html', {**route_context(request), 'cart': cart, 'items': items})


@login_required
def checkout(request):
    cart = cart_service.get_cart(request.current_user)
    items = cart_service.list_items(cart)
    addresses = Address.objects.filter(user=request.current_user)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_address':
            required = ['full_name', 'phone', 'line1', 'city', 'country']
            missing = [k for k in required if not request.POST.get(k)]
            if missing:
                messages.error(request, 'Missing address fields: ' + ', '.join(missing))
                return redirect('/checkout')
            Address.objects.filter(user=request.current_user, is_default=1).update(is_default=0)
            Address.objects.create(
                user=request.current_user,
                full_name=request.POST.get('full_name'),
                phone=request.POST.get('phone'),
                line1=request.POST.get('line1'),
                ward=request.POST.get('ward'),
                city=request.POST.get('city'),
                country=request.POST.get('country'),
                zip=request.POST.get('zip'),
                is_default=1,
            )
            messages.success(request, 'Address added')
            return redirect('/checkout')
        else:
            address_id = request.POST.get('address_id')
            if not address_id:
                messages.error(request, 'Please select an address')
                return redirect('/checkout')
            coupon_code = request.POST.get('coupon_code')
            try:
                orders_service.create_from_cart(request.current_user, address_id=address_id, coupon_code=coupon_code)
                messages.success(request, 'Order placed successfully')
                return redirect('/orders')
            except Exception as exc:
                messages.error(request, str(exc))
    return render(request, 'pages/checkout.html', {**route_context(request), 'cart': cart, 'items': items, 'addresses': addresses})


@login_required
def orders_list(request):
    from payments.models import Payment
    orders = list(orders_service.list_orders(request.current_user))
    payments = Payment.objects.filter(order__in=orders).order_by('-id')
    payment_map = {}
    for p in payments:
        if p.order_id not in payment_map:
            payment_map[p.order_id] = p.status
    orders_with_payment = []
    for o in orders:
        orders_with_payment.append({'order': o, 'payment_status': payment_map.get(o.id)})
    return render(request, 'pages/orders.html', {**route_context(request), 'orders_with_payment': orders_with_payment})


@login_required
def order_detail(request, order_id):
    order = orders_service.get_order(order_id, request.current_user)
    if not order:
        return redirect('/orders')
    from payments.models import Payment
    payment = Payment.objects.filter(order=order).order_by('-id').first()
    return render(request, 'pages/order_detail.html', {**route_context(request), 'order': order, 'payment': payment})


@login_required
def payments_page(request):
    methods = payments_ui_service.list_methods()
    orders = payments_ui_service.list_orders(request.current_user)
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        method_code = request.POST.get('method_code')
        if not order_id or not method_code:
            messages.error(request, 'Please select order and method')
            return redirect('/payments')
        try:
            payment = payments_ui_service.create_payment(order_id, method_code)
            messages.success(request, f'Payment #{payment.id} created')
            return redirect('/payments')
        except Exception as exc:
            messages.error(request, str(exc))
    return render(request, 'pages/payments.html', {**route_context(request), 'methods': methods, 'orders': orders})


@login_required
def cancel_order(request, order_id):
    order = orders_service.get_order(order_id, request.current_user)
    if order:
        orders_service.cancel(order)
        messages.success(request, 'Order cancelled')
    return redirect('/orders')


@login_required
def wishlist_view(request):
    wishlist = Wishlist.objects.filter(user=request.current_user).first()
    items = WishlistItem.objects.filter(wishlist=wishlist) if wishlist else []
    return render(request, 'pages/wishlist.html', {**route_context(request), 'items': items})


@login_required
def wishlist_add(request, book_id):
    wishlist = Wishlist.objects.filter(user=request.current_user).first()
    if not wishlist:
        wishlist = Wishlist.objects.create(user=request.current_user, created_at=int(time.time()))
    WishlistItem.objects.create(wishlist=wishlist, book_id=book_id, added_at=int(time.time()))
    messages.success(request, 'Added to wishlist')
    return redirect('/wishlist')


@login_required
def wishlist_remove(request, item_id):
    WishlistItem.objects.filter(id=item_id, wishlist__user=request.current_user).delete()
    messages.success(request, 'Removed from wishlist')
    return redirect('/wishlist')


@login_required
def notifications_view(request):
    notifications = notifications_service.list_notifications(request.current_user)
    return render(request, 'pages/notifications.html', {**route_context(request), 'notifications': notifications})


@login_required
def mark_notification_read(request, notification_id):
    notifications_service.mark_read(notification_id, request.current_user)
    return redirect('/notifications')


@login_required
def support_list(request):
    tickets = support_service.list_tickets(request.current_user)
    if request.method == 'POST':
        subject = request.POST.get('subject')
        support_service.create_ticket(request.current_user, subject)
        messages.success(request, 'Ticket created')
        return redirect('/support')
    return render(request, 'pages/support.html', {**route_context(request), 'tickets': tickets})


@login_required
def support_detail(request, ticket_id):
    ticket = support_service.get_ticket(request.current_user, ticket_id)
    if not ticket:
        return redirect('/support')
    if request.method == 'POST':
        content = request.POST.get('content')
        support_service.add_message(request.current_user, ticket, content)
    messages_list = support_service.list_messages(ticket)
    return render(request, 'pages/support_detail.html', {**route_context(request), 'ticket': ticket, 'messages': messages_list})


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.method == 'POST':
        user = authenticate_user(request.POST.get('username'), request.POST.get('password'))
        if user:
            request.session['user_id'] = user.id
            request.session['roles'] = list(get_user_roles(user))
            return redirect('/')
        messages.error(request, 'Invalid credentials')
    return render(request, 'pages/auth_login.html', route_context(request))


@require_http_methods(["GET", "POST"])
def register_view(request):
    if request.method == 'POST':
        user = create_user(request.POST.get('username'), request.POST.get('password'), request.POST.get('email'))
        request.session['user_id'] = user.id
        request.session['roles'] = list(get_user_roles(user))
        return redirect('/')
    return render(request, 'pages/auth_register.html', route_context(request))


def logout_view(request):
    request.session.flush()
    return redirect('/auth/login')


@login_required
def profile_view(request):
    if request.method == 'POST':
        user = request.current_user
        user.email = request.POST.get('email')
        user.phone = request.POST.get('phone')
        user.save(update_fields=['email', 'phone'])
        messages.success(request, 'Profile updated')
    return render(request, 'pages/profile.html', route_context(request))


@require_role({ROLE_ADMIN})
def admin_dashboard(request):
    kpis = admin_service.kpis()
    return render(request, 'admin_ui/dashboard.html', {**route_context(request), 'kpis': kpis})


@require_role({ROLE_ADMIN})
def admin_books(request):
    books = admin_service.list_books()
    return render(request, 'admin_ui/books.html', {**route_context(request), 'books': books})


@require_role({ROLE_ADMIN})
def admin_users(request):
    users = admin_service.list_users()
    return render(request, 'admin_ui/users.html', {**route_context(request), 'users': users})


@require_role({ROLE_ADMIN})
def admin_orders(request):
    from orders.models import Order
    orders = Order.objects.all().order_by('-id')
    return render(request, 'admin_ui/orders.html', {**route_context(request), 'orders': orders})


@require_role({ROLE_ADMIN})
def admin_shipping(request):
    from shipping.models import Carrier, ShippingMethod
    from shipping.services import ShipmentService
    shipments = shipping_service.list_shipments()
    carriers = Carrier.objects.all()
    methods = ShippingMethod.objects.all()
    if request.method == 'POST':
        try:
            ShipmentService().createShipment(
                request.POST.get('order_id'),
                request.POST.get('address_id'),
                request.POST.get('method_id'),
                request.POST.get('carrier_id'),
            )
            messages.success(request, 'Shipment created')
            return redirect('/admin-ui/shipping')
        except Exception as exc:
            messages.error(request, str(exc))
    return render(
        request,
        'admin_ui/shipping.html',
        {**route_context(request), 'shipments': shipments, 'carriers': carriers, 'methods': methods},
    )


@require_role({ROLE_ADMIN})
def admin_shipment_status(request, shipment_id, status):
    from shipping.services import ShipmentService
    try:
        ShipmentService().updateShipmentStatus(shipment_id, int(status))
        messages.success(request, 'Shipment status updated')
    except Exception as exc:
        messages.error(request, str(exc))
    return redirect('/admin-ui/shipping')


@require_role({ROLE_ADMIN})
def admin_categories(request):
    categories = admin_service.list_categories()
    return render(request, 'admin_ui/categories.html', {**route_context(request), 'categories': categories})


@require_role({ROLE_ADMIN})
def admin_tags(request):
    tags = admin_service.list_tags()
    return render(request, 'admin_ui/tags.html', {**route_context(request), 'tags': tags})


@require_role({ROLE_ADMIN})
def admin_authors(request):
    authors = admin_service.list_authors()
    return render(request, 'admin_ui/authors.html', {**route_context(request), 'authors': authors})


@require_role({ROLE_ADMIN})
def admin_publishers(request):
    publishers = admin_service.list_publishers()
    return render(request, 'admin_ui/publishers.html', {**route_context(request), 'publishers': publishers})


@require_role({ROLE_ADMIN})
def admin_payments(request):
    from payments.models import Payment
    payments = Payment.objects.all().order_by('-id')
    return render(request, 'admin_ui/payments.html', {**route_context(request), 'payments': payments})


@require_role({ROLE_ADMIN})
def admin_payment_confirm(request, payment_id):
    try:
        payments_ui_service.confirm(payment_id, success=True)
        messages.success(request, 'Payment confirmed')
    except Exception as exc:
        messages.error(request, str(exc))
    return redirect('/admin-ui/payments')


@require_role({ROLE_ADMIN})
def admin_payment_fail(request, payment_id):
    try:
        payments_ui_service.confirm(payment_id, success=False)
        messages.success(request, 'Payment marked failed')
    except Exception as exc:
        messages.error(request, str(exc))
    return redirect('/admin-ui/payments')


@require_role({ROLE_ADMIN})
def admin_reviews(request):
    from catalog.models import Review
    reviews = Review.objects.all().order_by('-id')
    return render(request, 'admin_ui/reviews.html', {**route_context(request), 'reviews': reviews})


@require_role({ROLE_ADMIN})
def admin_review_approve(request, review_id):
    reviews_ui_service.approve(review_id, approved=True)
    messages.success(request, 'Review approved')
    return redirect('/admin-ui/reviews')


@require_role({ROLE_ADMIN})
def admin_review_reject(request, review_id):
    reviews_ui_service.approve(review_id, approved=False)
    messages.success(request, 'Review rejected')
    return redirect('/admin-ui/reviews')


@require_role({ROLE_ADMIN})
def admin_support_list(request):
    from support.models import SupportTicket
    tickets = SupportTicket.objects.all().order_by('-id')
    return render(request, 'admin_ui/support.html', {**route_context(request), 'tickets': tickets})


@require_role({ROLE_ADMIN})
def admin_support_detail(request, ticket_id):
    from support.models import SupportTicket, TicketMessage
    ticket = SupportTicket.objects.filter(id=ticket_id).first()
    if not ticket:
        return redirect('/admin-ui/support')
    if request.method == 'POST':
        TicketMessage.objects.create(
            user=request.current_user,
            support_ticket=ticket,
            content=request.POST.get('content'),
            created_at=int(time.time()),
        )
    messages_list = TicketMessage.objects.filter(support_ticket=ticket).order_by('created_at')
    return render(
        request,
        'admin_ui/support_detail.html',
        {**route_context(request), 'ticket': ticket, 'messages': messages_list},
    )


@require_role({ROLE_INVENTORY})
def inventory_dashboard(request):
    items = inventory_service.list_items()
    return render(request, 'inventory_ui/dashboard.html', {**route_context(request), 'items': items})


@require_role({ROLE_INVENTORY})
def inventory_books(request):
    service = InventoryStaffService()
    from catalog.models import Category, Publisher, Language, BookFormat, Book
    categories = Category.objects.all()
    publishers = Publisher.objects.all()
    languages = Language.objects.all()
    formats = BookFormat.objects.all()
    books = Book.objects.all().order_by('-id')[:50]
    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'add':
                required = ['title', 'price', 'category_id', 'publisher_id', 'language_id', 'book_format_id', 'pages']
                missing = [k for k in required if not request.POST.get(k)]
                if missing:
                    raise ValueError('Missing required fields: ' + ', '.join(missing))
                service.addBook(
                    request.POST.get('title'),
                    request.POST.get('price'),
                    request.POST.get('category_id'),
                    request.POST.get('publisher_id'),
                    request.POST.get('language_id'),
                    request.POST.get('book_format_id'),
                    request.POST.get('pages'),
                    request.POST.get('isbn'),
                    request.POST.get('image_url'),
                )
                messages.success(request, 'Book added')
            elif action == 'update':
                service.updateBook(
                    request.POST.get('book_id'),
                    title=request.POST.get('title'),
                    price=request.POST.get('price'),
                )
                messages.success(request, 'Book updated')
            elif action == 'remove':
                service.removeBook(request.POST.get('book_id'))
                messages.success(request, 'Book removed')
        except Exception as exc:
            messages.error(request, str(exc))
    return render(
        request,
        'inventory_ui/books.html',
        {
            **route_context(request),
            'categories': categories,
            'publishers': publishers,
            'languages': languages,
            'formats': formats,
            'books': books,
        },
    )


@require_role({ROLE_INVENTORY})
def inventory_receipts(request):
    receipts = inventory_service.list_receipts()
    from inventory.services import InventoryStaffService
    from inventory.models import Warehouse
    from catalog.models import BookEdition
    service = InventoryStaffService()
    warehouses = Warehouse.objects.all()
    editions = BookEdition.objects.select_related('book').all().order_by('-id')[:100]
    if request.method == 'POST':
        try:
            warehouse_id = request.POST.get('warehouse_id')
            book_edition_id = request.POST.get('book_edition_id')
            qty = request.POST.get('qty')
            if not warehouse_id or not book_edition_id:
                raise ValueError('Please select warehouse and book edition')
            if not qty or int(qty) <= 0:
                raise ValueError('Quantity must be greater than 0')
            receipt = service.receive_stock_simple(
                warehouse_id,
                book_edition_id,
                int(qty),
            )
            messages.success(request, f'Receipt #{receipt.id} created')
            return redirect('/inventory-ui/receipts')
        except Exception as exc:
            messages.error(request, str(exc))
    return render(
        request,
        'inventory_ui/receipts.html',
        {**route_context(request), 'receipts': receipts, 'warehouses': warehouses, 'editions': editions},
    )


@require_role({ROLE_INVENTORY})
def inventory_movements(request):
    movements = inventory_service.list_movements()
    return render(request, 'inventory_ui/movements.html', {**route_context(request), 'movements': movements})
