from courses.models import WishlistItem

from .utils import is_teacher


def role(request):
    """Makes `is_teacher` and user wishlist IDs available in every template."""
    wish_ids = []
    if request.user.is_authenticated:
        wish_ids = list(
            WishlistItem.objects.filter(user=request.user).values_list("course_id", flat=True)
        )
    return {
        "is_teacher": is_teacher(request.user),
        "wishlist_ids": wish_ids,
    }
