from django.db import models



# models.py







from django.db import models
from django.contrib.auth.models import User

class PropertyPost(models.Model):
    PURPOSE_CHOICES = (('Sale', 'Sale'), ('Rent', 'Rent'))
    
    # Fixed: Make transaction_uuid unique and auto-generate
    transaction_uuid = models.CharField(
        max_length=100, 
        blank=True, 
        null=True, 
        unique=True
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    purpose = models.CharField(max_length=10, choices=PURPOSE_CHOICES)
    category = models.CharField(max_length=50)
    title = models.CharField(max_length=255)
    description = models.TextField()
    address = models.TextField()
    
    # Fixed: Add blank=True, null=True for optional location fields
    latitude = models.CharField(max_length=50, blank=True, null=True)
    longitude = models.CharField(max_length=50, blank=True, null=True)
    
    # Fixed: Add blank=True, null=True for optional size fields
    size = models.CharField(max_length=50, blank=True, null=True)
    size_unit = models.CharField(max_length=50, blank=True, null=True)
    
    price = models.CharField(max_length=50)
    
    # Fixed: Add blank=True, null=True for optional thumbnail
    thumbnail_image = models.ImageField(
        upload_to='thumbnails/', 
        blank=True, 
        null=True
    )
    supplementary_images = models.TextField(blank=True, null=True)  # comma-separated names
    video = models.FileField(upload_to='videos/', blank=True, null=True)
    
    active_status = models.BooleanField(default=True)
    sold_status = models.BooleanField(default=False)
    posted_at = models.DateTimeField()
    
   

    def __str__(self):
        return f"{self.title} ({self.purpose})"
    
    def save(self, *args, **kwargs):
        # Auto-generate transaction_uuid if not provided
        if not self.transaction_uuid:
            self.transaction_uuid = str(uuid.uuid4())
        super().save(*args, **kwargs)
    
    # Helper method to handle supplementary images
    def get_supplementary_images_list(self):
        """Return list of supplementary image names"""
        if self.supplementary_images:
            return [img.strip() for img in self.supplementary_images.split(',') if img.strip()]
        return []
    
    def add_supplementary_image(self, image_name):
        """Add an image name to supplementary_images"""
        current_images = self.get_supplementary_images_list()
        if image_name not in current_images:
            current_images.append(image_name)
            self.supplementary_images = ','.join(current_images)
    
    def remove_supplementary_image(self, image_name):
        """Remove an image name from supplementary_images"""
        current_images = self.get_supplementary_images_list()
        if image_name in current_images:
            current_images.remove(image_name)
            self.supplementary_images = ','.join(current_images) if current_images else ''

    class Meta:
        db_table = "Listing"
        ordering = ['-posted_at']


#payment 
# models.py
from django.db import models

class ListingFee(models.Model):
    house_sale = models.IntegerField()
    land_sale = models.IntegerField()
    house_rent = models.IntegerField()
    land_rent = models.IntegerField()
    apartment = models.IntegerField()

    class Meta:
        db_table = 'listing_fee'  # Matches your MySQL table name
        managed = False  # Prevent Django from altering or creating the table

    def __str__(self):
        return f"Listing Fee ID {self.id}"


class Payment(models.Model):
    transaction_uuid = models.CharField(max_length=100, unique=True)
    transaction_id = models.CharField(max_length=100) 
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20)  # e.g. 'COMPLETED', 'FAILED'
    title = models.CharField(max_length=255, null=True, blank=True)
    purpose = models.CharField(max_length=50, null=True, blank=True)
    category = models.CharField(max_length=100, null=True, blank=True)  # still useful if needed separately
    created_at = models.DateTimeField()

    def __str__(self):
        return f"Payment {self.transaction_id} ({self.status})"

    class Meta:
        db_table = "payment"



# accounts/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    description = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    last_seen       = models.DateTimeField(default=timezone.now)   # ← new

    def __str__(self):
        return self.user.username
    
    class Meta:
        db_table = 'profile'

# ✅ Auto-create or update UserProfile when User is saved
@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    else:
        instance.userprofile.save()


# models.py
from django.db import models
from django.contrib.auth.models import User

class ChatMessage(models.Model):
    sender     = models.ForeignKey(User, related_name='sent_messages',     on_delete=models.CASCADE)
    receiver   = models.ForeignKey(User, related_name='received_messages', on_delete=models.CASCADE)
    message    = models.TextField()
    timestamp  = models.DateTimeField(auto_now_add=True)
    seen       = models.BooleanField(default=False)

    # NEW — users who have soft‑deleted this message
    deleted_by = models.ManyToManyField(User, related_name='deleted_messages', blank=True)
    attachment = models.FileField(upload_to='chat_attachments/', null=True, blank=True)

    def __str__(self):
        return f"{self.sender} → {self.receiver}: {self.message[:20]}"

    # helper: visible for a given user?
    def is_visible_to(self, user):
        return not self.deleted_by.filter(id=user.id).exists()
    class Meta:
        db_table = 'message'

from django.contrib.auth import get_user_model
User = get_user_model()

class Watchlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    property = models.ForeignKey(PropertyPost, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('user', 'property')
        db_table = "watchlist"








#admin 
from django.db import models
from django.contrib.auth.hashers import make_password, check_password

class AdminUser(models.Model):
    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=255)  # Will store hashed passwords
    is_superuser = models.BooleanField(default=False)

    class Meta:
        db_table = 'admin'  # this sets the actual table name in DB

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.username
    
    
    
    
    
    
from django.db import models

class SiteSetting(models.Model):
    brand_name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    logo = models.ImageField(upload_to='site_logo/', blank=True, null=True)
    facebook_link = models.URLField(blank=True, null=True)
    twitter_link = models.URLField(blank=True, null=True)
    linkedin_link = models.URLField(blank=True, null=True)
    instagram_link = models.URLField(blank=True, null=True)
    
    
    email = models.EmailField(blank=True, null=True)
    phone_no = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.brand_name or "Site Settings"
    class Meta:
        db_table = 'setting'  # <-- this sets the table name
