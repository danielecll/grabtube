from django.urls import path
from .youtube import video_status, generate_video, processing_view, process, get_name
from .views import register, user_login, user_logout, create_checkout_session, stripe_webhook, payment_successful, payment_failed, subscribe
from django.contrib.auth import views as auth_views


urlpatterns = [
    path('check-status/<task_id>/', video_status, name='video_status'),
    path('processing/<task_id>/<s>', processing_view, name='processing'),
    path('', get_name, name = 'home'),
    path('sf/', process, name='sf'),
    path("register/", register, name="register"),
    path("login/", user_login, name="login"),
    path("logout/", user_logout, name="logout"),
    path("subscribe/<str:plan>/", create_checkout_session, name="subscribe"),
    path("webhook/", stripe_webhook, name="stripe_webhook"),
    path('payment/success/', payment_successful, name='payment_successful'),
    path('payment/failure/', payment_failed, name='payment_failed'),
    path('subscribe/', subscribe, name="subscribe"),
    path('password_reset/', auth_views.PasswordResetView.as_view(
         template_name='password_reset.html',
         email_template_name='password_reset_email.html',
         subject_template_name='password_reset_subject.txt'
    ), name='password_reset'),

    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(
         template_name='password_reset_done.html'
    ), name='password_reset_done'),

    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
         template_name='password_reset_confirm.html'
    ), name='password_reset_confirm'),

    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
         template_name='password_reset_complete.html'
    ), name='password_reset_complete'),
]

