import os
import stripe
from dotenv import load_dotenv
load_dotenv()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_xxx")

PRICE_CENTS = 500  # e.g., $5.00
CURRENCY = "usd"

def create_checkout_session(user_sub, success_url, cancel_url):
    """
    Create a Checkout Session in Stripe test mode. In a production app,
    you'd store mapping from session -> user_sub to process webhook.
    """
    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": CURRENCY,
                "product_data": {"name": "Pro License - ToDo App"},
                "unit_amount": PRICE_CENTS,
            },
            "quantity": 1
        }],
        mode="payment",
        success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=cancel_url,
        metadata={"user_sub": user_sub}
    )
    return session.id

# NOTE: You must create a webhook endpoint to listen to 'checkout.session.completed'
# then assign the 'pro' role in Keycloak for that user. For the assignment,
# handling the creation of the checkout session and testing with Stripe test UI suffices.
