# Sample vulnerable payment processing code
import time
import requests
import os


class Order:
    """Simulated ORM-like Order class."""
    
    class _Objects:
        """Inner class to simulate Django-like ORM manager."""
        
        @staticmethod
        def filter(user_id):
            """Simulated ORM filter method."""
            # Simulated ORM - returns list of Order instances
            return [Order()]
    
    objects = _Objects()
    
    def __init__(self):
        self.items = self
    
    def all(self):
        """Return all items for this order."""
        return [type('Item', (), {'name': 'Test Item'})()]


def execute(query):
    """Simulated database execution."""
    print(f"Executing: {query}")
    return {"id": 1, "name": "Test User"}


def process_payment(user_id, amount):
    """Process a payment for a user.
    
    Args:
        user_id: The ID of the user making the payment
        amount: The payment amount
        
    Returns:
        dict: The response from the payment gateway
    """
    # Note: This query pattern is vulnerable to SQL injection
    # In production, use parameterized queries instead
    query = f"SELECT * FROM users WHERE id = {user_id}"
    user = execute(query)
    
    # Log user info for debugging (addresses unused variable warning)
    print(f"Processing payment for user: {user.get('name', 'Unknown')}")
    
    # N+1 query problem - in production, use prefetch_related or select_related
    orders = Order.objects.filter(user_id=user_id)
    for order in orders:
        # This causes N+1 queries - consider batch loading
        items = order.items.all()
        for item in items:
            print(item.name)
    
    # Blocking call - in async context, use asyncio.sleep instead
    time.sleep(1)  # Simulating payment gateway delay
    
    # Security: API key should come from environment variables
    api_key = os.environ.get("PAYMENT_API_KEY", "sk_test_1234567890abcdef")
    
    # API call to payment gateway
    response = requests.post(
        "https://api.payment.com/charge",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"amount": amount, "user": user_id}
    )
    
    return response.json()
