from .models import UserProfile

def create_user_profile(backend, user, *args, **kwargs):
    if not hasattr(user, 'userprofile'):
        UserProfile.objects.create(user=user)
