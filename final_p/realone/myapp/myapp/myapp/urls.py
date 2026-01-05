from django.contrib import admin


from django.conf import settings
from django.conf.urls.static import static

from django.urls import path, include
from django.shortcuts import redirect

from myapp.views import test, home, home_view, logout_view
from myapp.views import signup  # Add at the top if not already
from myapp.views import postpage
from myapp.views import seller_settings
from . import views

from django.views.generic import TemplateView



urlpatterns = [
    
     path('house/', views.ghar_view, name='ghar_view'),
    path('index/', test),
    path('auth/', include('social_django.urls', namespace='social')),  # Google OAuth
    path('home/', home, name='home'),  # Redirect after login
    path('profile/', views.profile_view, name='profile'),
    path('', home_view, name='home_view'),
    path('logout/', logout_view, name='logout'),
    path('signup/', signup, name='signup'),
    path('email-login/', views.email_login_view, name='email_login'),
    
    
     path('edit-profile/', views.edit_profile, name='edit_profile'),   
     
     
     path('send-otp/', views.send_otp, name='send_otp'),
     
     
     
     
     
      path('post/', views.post, name='post'),
     
     
   path('dashboard/', views.dashboard, name='dashboard'),
    path('add-property/', views.add_property, name='add_property'),
    path('properties/active/', views.active_properties, name='active_properties'),
    path('properties/sold/', views.sold_properties, name='sold_properties'),
    path('billings/', views.billings, name='billings'),
    #path('messages/', views.messages, name='messages'),
    path('settings/', views.seller_settings, name='seller_settings'),
    #path('post-property/', views.post_property, name='post_property'),
    path('save-property-after-payment/', views.save_property_after_payment, name='save_property_after_payment'),
    path('get-listing-fee/', views.get_listing_fee, name='get-listing-fee'),
    
    #  path('check_esewa_transaction/', views.check_esewa_transaction, name='check_esewa_transaction'),
   path("upload-property-files-temp/", views.upload_property_files_temp, name="upload_property_files_temp"),
  
     path('payment-success/', views.payment_success, name='payment_success'),
     path('payment-failed/', views.payment_failed, name='payment_failed'),
     
       path('seller/add_property/', views.add_property, name='add_property_seller'),
      path("verify_esewa/", views.verify_esewa_transaction, name="verify_esewa"),
      path('toggle-status/', views.toggle_sold_status, name='toggle_sold_status'),





    path('api/property-locations/', views.property_locations, name='property_locations'),
     
     
     
     # urls.py
    path('property/<int:id>/', views.property_detail, name='property_detail'),

# Chat URLs
    path('chat/get-messages/<int:user_id>/', views.get_messages, name='get_messages'),
    path('chat/last-seen/<int:user_id>/', views.get_last_seen, name='get_last_seen'),
    path('chat/send-message/', views.send_message, name='send_message'),
    
    # Optional: inbox and message views if you want dedicated pages
    path('inbox/', views.inbox_view, name='inbox'),
    path('message/<int:receiver_id>/', views.message_view, name='message_view'),

    # Chat URLs
   path('chat/first-conversation/', views.load_first_conversation, name='load_first_conversation'),
    path('chat/get-inbox-updates/', views.get_inbox_updates, name='get_inbox_updates'),
   path('chat/mark-seen/<int:receiver_id>/', views.mark_seen, name='chat_mark_seen'),
path('chat/last-seen/<int:user_id>/', views.get_last_seen, name='last_seen'),

# urls.py
path('chat/delete-message/<int:message_id>/', views.delete_message, name='delete_message'),

path('chat/check-new-messages/', views.check_new_messages, name='check_new_messages'),

path('chat/delete-conversation/<int:partner_id>/', views.delete_conversation, name='delete_conversation'),

path('properties/', views.properties, name='properties'),
 path('watchlist/toggle/<int:property_id>/', views.toggle_watchlist, name='toggle_watchlist'),
 path('watchlist/', views.user_watchlist, name='user_watchlist'),
 path('watchlist/status/<int:property_id>/', views.watchlist_status, name='watchlist_status'),

path('shorts/', views.shorts_view, name='shorts_view'),



#Admin part url
path('', lambda request: redirect('dashboard_view', permanent=False)),
 path('admin/', views.AdminLogin, name='admin'),
 path('admin/dashboard/', views.basepage, name='admin_dashboard'),
 path('admin/dashboard_view/', views.dashboard_view, name='dashboard_view'),
 path('admin/user-list/', views.user_list, name='user_list'),
  path('users/delete/<int:user_id>/', views.user_delete, name='user_delete'),
  path('users/edit/<int:user_id>/', views.user_edit, name='user_edit'),
path('admin/property-listing/', views.property_listing, name='property_listing'),
path('listings/delete/<int:listing_id>/', views.listing_delete, name='listing_delete'),

path('listings/edit/<int:listing_id>/', views.listing_edit_view, name='listing_edit'),
path('admin/transaction/',views.view_transaction_admin ,name='view_transaction_admin' ),
path('admin/listingfeee',views.listingfeeedit,name='listingfeeedit'),
path('admin/settings/', views.settingss, name='settingss'),
path('admin/logout/', views.admin_logout, name='admin_logout'),

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)





