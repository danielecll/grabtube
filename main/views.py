from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect
import stripe
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from .models import CustomUser
from django.contrib.auth import get_user_model
from .forms import CustomUserCreationForm
from django.contrib.auth.hashers import check_password


proxies = {
    "http": "http://14a12592ef281:927dad4b03@88.209.235.192:12323",
    "https": "http://14a12592ef281:927dad4b03@88.209.235.192:12323"
}

def subscribe(request):
    return render(request, "subscribe.html")

def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/subscribe/")
    else:
        form = CustomUserCreationForm()
    return render(request, "register.html", {"form": form})

def user_login(request):
    if request.method == "POST":
        email = request.POST["email"]
        password = request.POST["password"]
        user = authenticate(email=email, password=password) 
        if user:
            login(request, user)
            return redirect("/")
        else:
            return render(request, "login.html", context={"wrong": "true"})
    return render(request, "login.html")

def user_logout(request):
    logout(request)
    return redirect("home")



stripe.api_key = settings.STRIPE_SECRET_KEY

# Stripe Pricing IDs (from Stripe Dashboard)
PRICE_MONTHLY = "price_1QmGBqBHbrkKYZYpxNkrVuy9"
PRICE_YEARLY = "price_1QmGHkBHbrkKYZYpmOOQivz5"

@login_required
def create_checkout_session(request, plan):
    user = request.user
    if not user.stripe_customer_id:
        customer = stripe.Customer.create(email=user.email)
        user.stripe_customer_id = customer.id
        user.save()

    price_id = PRICE_MONTHLY if plan == "monthly" else PRICE_YEARLY

    session = stripe.checkout.Session.create(
        customer=user.stripe_customer_id, 
        payment_method_types=["card"],
        line_items=[{"price": price_id, "quantity": 1}],
        mode="subscription",
        success_url=request.build_absolute_uri(reverse("payment_successful")),
        cancel_url=request.build_absolute_uri(reverse("payment_failed")),
    )
    return redirect(session.url)

@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.headers.get("Stripe-Signature")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except stripe.error.SignatureVerificationError:
        return HttpResponse("Webhook signature verification failed", status=400)

    if event["type"] == "invoice.payment_succeeded":
        subscription = event["data"]["object"]["subscription"]
        customer_id = event["data"]["object"]["customer"]

        user = CustomUser.objects.filter(stripe_customer_id=customer_id).first()
        if user:
            user.is_subscribed = True
            user.save()

    if event["type"] == "customer.subscription.deleted":
        customer_id = event["data"]["object"]["customer"]

        user = CustomUser.objects.filter(stripe_customer_id=customer_id).first()
        if user:
            user.is_subscribed = False
            user.save()

    return HttpResponse("Webhook received", status=200)

def payment_successful(request):
    # Any additional context for the success page can go here
    return render(request, 'payment_successful.html')

def payment_failed(request):
    # Any error details for the failure page
    return render(request, 'payment_failed.html')



def authenticate(email=None, password=None):
    try:
        # Get the corresponding user.
        user = CustomUser.objects.get(email=email)
        #  If password, matches just return the user. Otherwise, return None.
        if check_password(password, user.password):
            return user
        return None
    except CustomUser.DoesNotExist:
        # No user was found.
        return None
    

