from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from orders.models import Order


def account_page(request):
    return render(request, "login.html")


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        if password != password2:
            return render(request, "login.html", {"error": "Passwords do not match"})
        if User.objects.filter(username=username).exists():
            return render(request, "login.html", {"error": "Username already exists"})
        if User.objects.filter(email=email).exists():
            return render(request, "login.html", {"error": "Email already exists"})

        User.objects.create_user(username=username, email=email, password=password)
        return render(request, "login.html", {"success": "Account created successfully"})

    return redirect("/account/")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("/profile/")
        else:
            return render(request, "login.html", {"error": "Invalid username or password"})
    return redirect('/profile/')


def logout_view(request):
    logout(request)
    return redirect("/account/")


@login_required(login_url="/account/")
def profile_view(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "profile.html", {"orders": orders})


@login_required(login_url="/account/")
def profile_update_view(request):
    if request.method == "POST":
        user = request.user
        email = request.POST.get("email", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()

        if email and email != user.email:
            if User.objects.filter(email=email).exclude(pk=user.pk).exists():
                orders = Order.objects.filter(user=user).order_by("-created_at")
                return render(request, "profile.html", {
                    "orders": orders,
                    "error": "Email already in use.",
                    "active_tab": "info",
                })
            user.email = email

        user.first_name = first_name
        user.last_name = last_name
        user.save()

    return redirect("/profile/")


@login_required(login_url="/account/")
def change_password_view(request):
    if request.method == "POST":
        user = request.user
        old_password = request.POST.get("old_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        if not user.check_password(old_password):
            orders = Order.objects.filter(user=user).order_by("-created_at")
            return render(request, "profile.html", {
                "orders": orders,
                "error": "Current password is incorrect.",
                "active_tab": "info",
            })

        if new_password != confirm_password:
            orders = Order.objects.filter(user=user).order_by("-created_at")
            return render(request, "profile.html", {
                "orders": orders,
                "error": "New passwords do not match.",
                "active_tab": "info",
            })

        user.set_password(new_password)
        user.save()
        update_session_auth_hash(request, user)

    return redirect("/profile/")
