from django.urls import path
from payments import views

urlpatterns = [
    path('payments', views.PaymentListCreateView.as_view()),
    path('payments/<int:payment_id>/confirm', views.PaymentConfirmView.as_view()),
    path('payments/<int:payment_id>/fail', views.PaymentFailView.as_view()),
    path('coupons/validate', views.CouponValidateView.as_view()),
    path('coupons/apply', views.CouponApplyView.as_view()),
    path('refunds', views.RefundCreateView.as_view()),
    path('promotions', views.PromotionListCreateView.as_view()),
    path('promotions/<int:promotion_id>', views.PromotionDetailView.as_view()),
    path('discount-rules', views.DiscountRuleListCreateView.as_view()),
    path('discount-rules/<int:rule_id>', views.DiscountRuleDetailView.as_view()),
]
