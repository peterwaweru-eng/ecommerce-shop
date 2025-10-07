from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.contrib.auth.signals import user_logged_in
from .models import Cart, CartItem


@receiver(user_logged_in)
def merge_anonymous_cart(sender, user, request, **kwargs):
    """
    Merge anonymous cart with user's cart when they log in
    """
    if request and hasattr(request, 'session'):
        anonymous_cart_id = request.session.get('anonymous_cart_id')
        if anonymous_cart_id:
            try:
                # Get the anonymous cart
                anonymous_cart = Cart.objects.get(id=anonymous_cart_id, user=None)
                
                # Get or create user's cart
                user_cart, created = Cart.objects.get_or_create(
                    user=user,
                    defaults={'owner_name': f"{user.first_name} {user.last_name}".strip()}
                )
                
                # Move items from anonymous cart to user cart
                for item in anonymous_cart.items.all():
                    # Check if item already exists in user cart
                    existing_item = user_cart.items.filter(product=item.product).first()
                    if existing_item:
                        # Add quantities
                        existing_item.quantity += item.quantity
                        existing_item.save()
                    else:
                        # Create new item
                        item.cart = user_cart
                        item.save()
                
                # Delete the anonymous cart
                anonymous_cart.delete()
                
                # Clear the session
                del request.session['anonymous_cart_id']
                
            except Cart.DoesNotExist:
                # Anonymous cart doesn't exist, just clear the session
                if 'anonymous_cart_id' in request.session:
                    del request.session['anonymous_cart_id']
