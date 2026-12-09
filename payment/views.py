
import stripe

from django.conf import settings
from django.utils import timezone
from django.db import transaction
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from orders.models import Order
from .models import Payment
from .permissions import IsBuyer
from notification.tasks import (
    send_payment_success_email,
    send_vendor_order_notification
)

stripe.api_key = settings.STRIPE_SECRET_KEY


class CreatePaymentIntentView(APIView):
    permission_classes = [IsAuthenticated, IsBuyer]

    def post(self, request):
        user = request.user
        order_id = request.data.get('order_id')

        try:
            order = Order.objects.get(
                id=order_id,
                user=user
            )
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found."},
                status=404
            )

        if order.payment_status == 'success':
            return Response(
                {"error": "Payment already completed."},
                status=400
            )

        try:
            payment_obj, created = Payment.objects.get_or_create(
                order=order,
                defaults={
                    'payment_method': 'stripe',
                    'amount': order.total_amount,
                    'status': 'pending',
                }
            )

            intent = stripe.PaymentIntent.create(
                amount=int(order.total_amount * 100),
                currency='usd',
                metadata={
                    'order_id': str(order.id),
                    'user_id': str(user.id)
                },
            )

            payment_obj.transaction_id = intent.id
            payment_obj.save()

            return Response({
                "client_secret": intent.client_secret
            })

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=500
            )


@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookAPIView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):
        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

        try:
            event = stripe.Webhook.construct_event(
                payload,
                sig_header,
                settings.STRIPE_WEBHOOK_SECRET
            )
        except (ValueError, stripe.error.SignatureVerificationError):
            return HttpResponse(status=400)

        if event["type"] == "payment_intent.succeeded":

            intent = event["data"]["object"]
            transaction_id = intent["id"]
            order_id = intent["metadata"].get("order_id")

            try:
                with transaction.atomic():

                    payment_obj = Payment.objects.select_for_update().get(
                        transaction_id=transaction_id
                    )

                    if payment_obj.status == "success":
                        return HttpResponse(status=200)

                    order = Order.objects.get(id=order_id)

                    payment_obj.status = "success"
                    payment_obj.paid_at = timezone.now()
                    payment_obj.save()

                    order.payment_status = "success"
                    order.status = "paid"
                    order.save()

                    user_id = order.user.id
                    amount = str(order.total_amount)

                    send_payment_success_email.delay(
                        order_id, user_id, amount
                    )

                    for item in order.items.all():
                        vendor = item.product.vendor

                        if vendor.user.email:
                            send_vendor_order_notification.delay(
                                vendor.user.id,
                                order_id,
                                item.product.name
                            )

            except (Payment.DoesNotExist, Order.DoesNotExist):
                return HttpResponse(status=404)

        elif event["type"] == "payment_intent.payment_failed":

            intent = event["data"]["object"]

            try:
                payment_obj = Payment.objects.get(
                    transaction_id=intent["id"]
                )
                payment_obj.status = "failed"
                payment_obj.save()

            except Payment.DoesNotExist:
                return HttpResponse(status=404)

        return HttpResponse(status=200)
  
             

           