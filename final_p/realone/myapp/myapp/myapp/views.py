from datetime import timezone
from multiprocessing import context
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import logout, update_session_auth_hash


from django.contrib.auth.models import User
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt  # Optional for API use
from django.core.exceptions import ValidationError
from django.core.validators import validate_email




import random
import json
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from datetime import timedelta
from django.utils.dateparse import parse_datetime
from django.utils import timezone
from .models import PropertyPost
import os
from django.conf import settings
from django.shortcuts import render





# monkey patch to add `description` field to default User model
# from django.contrib.auth.models import User
# from django.db import models

# if not hasattr(User, 'description'):
#     User.add_to_class('description', models.TextField(blank=True, null=True))
    
    

def test(request):
    print("hello from view")
    return HttpResponse("<h1>hello mf</h1>")



@login_required
def home(request):
    picture_url = None
    if request.user.is_authenticated:
        social = request.user.social_auth.filter(provider='google-oauth2').first()
        if social:
            picture_url = social.extra_data.get('picture')

    # Convert queryset to list of dicts
    

    return render(request, 'index.html', {
        'user': request.user,
        'picture_url': picture_url,
        
    })



def home_view(request):
    # Convert queryset to list of dicts
    return render(request, 'index.html')

# def login(request):
#     return render(request, 'login.html')

def logout_view(request):
    logout(request)           # Clears user session
    request.session.flush()   # Optional: Ensure all session data cleared
    return redirect('home_view')  # Redirect to homepage (change if needed)



# views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate

def profile_view(request):
    if not request.user.is_authenticated:
        if request.GET.get('ajax') == '1':
            return JsonResponse({'error': 'Please login first!'}, status=401)
        else:
            from django.contrib import messages
            messages.warning(request, 'Please login to view your profile.')
            return redirect('/')  # or use `reverse('login')`

    context = {
        'user': request.user,
        'dark_mode': True,
    }

    if request.GET.get('ajax') == '1':
        return render(request, 'includes/profile.html', context)
    else:
        return render(request, 'includes/profile.html', context)





def postpage(request):
    return render(request, 'post.html')



def send_otp(request):
    if request.method == 'POST':
        try:
            import json
            import random
            from datetime import datetime
            from zoneinfo import ZoneInfo
            from django.http import JsonResponse
            from django.core.mail import send_mail
            from django.contrib.auth.models import User

            data = json.loads(request.body)
            name = data.get('name')
            email = data.get('email')
            password = data.get('password')

            if not all([name, email, password]):
                return JsonResponse({'message': 'All fields are required.'}, status=400)

            if User.objects.filter(email=email).exists():
                return JsonResponse({'message': 'Email already registered, please login.'}, status=400)

            otp = str(random.randint(100000, 999999))
            nepal_tz = ZoneInfo('Asia/Kathmandu')

            request.session['signup_data'] = {
                'name': name,
                'email': email,
                'password': password,
                'otp': otp,
                'otp_created_at': datetime.now(nepal_tz).isoformat(),  # ✅ Fix here
            }
            request.session.set_expiry(600)  # 10 minutes

            send_mail(
                'Your OTP Code',
                f'Your OTP is: {otp}',
                'sarojbicte@gmai.com',  # Make sure this is a verified sender
                [email],
                fail_silently=False,
            )

            return JsonResponse({'message': 'OTP sent to email.', 'success': True})

        except json.JSONDecodeError:
            return JsonResponse({'message': 'Invalid JSON.'}, status=400)
        except Exception as e:
            return JsonResponse({'message': f'Error: {str(e)}'}, status=500)

    return JsonResponse({'message': 'Invalid request method.'}, status=405)


from django.http import JsonResponse
from django.shortcuts import redirect
from django.contrib import messages
from django.utils.dateparse import parse_datetime
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from zoneinfo import ZoneInfo  # Python 3.9+

def signup(request):
    if request.method == 'POST':
        otp_input = request.POST.get('otp', '').strip()
        signup_data = request.session.get('signup_data')

        # Nepal timezone instance (move outside conditions)
        nepal_tz = ZoneInfo('Asia/Kathmandu')

        # Check for missing session
        if not signup_data:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Session expired or OTP not requested.'})
            messages.error(request, "Session expired or OTP not requested.")
            return redirect('home_view')

        # Parse otp_created_at string back to datetime
        otp_created_at = parse_datetime(signup_data.get('otp_created_at'))

        # If datetime is naive, assign Nepal timezone
        if otp_created_at and otp_created_at.tzinfo is None:
            otp_created_at = otp_created_at.replace(tzinfo=nepal_tz)

        # Get current time in Nepal timezone
        now_nepal = datetime.now(nepal_tz)

        # Check OTP expiry (10 minutes)
        if not otp_created_at or now_nepal - otp_created_at > timedelta(minutes=10):
            del request.session['signup_data']
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'OTP expired. Please request a new one.'})
            messages.error(request, "OTP expired. Please request a new one.")
            return redirect('home_view')

        # Match OTP
        if otp_input != signup_data.get('otp'):
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Incorrect OTP.'})
            messages.error(request, "Incorrect OTP.")
            return redirect('home_view')

        # Check if user exists
        email = signup_data['email']
        if User.objects.filter(email=email).exists():
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Email already registered.'})
            messages.error(request, "Email already registered.")
            return redirect('home_view')

        # Create user
        user = User.objects.create_user(
            username=email,
            email=email,
            password=signup_data['password'],
            first_name=signup_data['name']
        )
        user.save()
        del request.session['signup_data']

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'Signup successful! Please log in.'})

        messages.success(request, "Signup successful! Please log in.")
        return redirect('home')

    return JsonResponse({'success': False, 'message': 'Invalid request method.'})

    
    
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib import messages
import logging

logger = logging.getLogger(__name__)

def email_login_view(request):
    if request.method == 'POST':
        email = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = User.objects.get(email=email)
            auth_user = authenticate(request, username=user.username, password=password)

            if auth_user is not None:
                login(request, auth_user)
                logger.info("Login successful for %s", email)
                return redirect(request.GET.get('next') or '/')
            else:
                logger.warning("Invalid password for %s", email)
                messages.error(request, "Invalid password.")
        except User.DoesNotExist:
            logger.warning("Login attempt with unknown email: %s", email)
            messages.error(request, "No user with this email.")
    
    return redirect(request.META.get('HTTP_REFERER', '/'))





def add_property(request):
    return render(request, 'seller/add_property.html', {'current_page': 'add_property'})




@login_required
def active_properties(request):
    user = request.user
    active_properties = PropertyPost.objects.filter(user=user, active_status=True, sold_status=0).order_by('-posted_at')


    # For each property, add a list of supplementary images
    for prop in active_properties:
        if prop.supplementary_images:
            prop.supplementary_images_list = [img.strip() for img in prop.supplementary_images.split(',')]
        else:
            prop.supplementary_images_list = []

    return render(request, 'seller/active_properties.html', {
        'current_page': 'active_properties',
        'properties': active_properties,
        'MEDIA_URL': settings.MEDIA_URL,
    })

@login_required
def sold_properties(request):
    user = request.user
    sold_properties = PropertyPost.objects.filter(user=user, active_status=True, sold_status=True).order_by('-posted_at')

    # For each property, add a list of supplementary images
    for prop in sold_properties:
        if prop.supplementary_images:
            prop.supplementary_images_list = [img.strip() for img in prop.supplementary_images.split(',')]
        else:
            prop.supplementary_images_list = []

    return render(request, 'seller/sold_properties.html', {
        'current_page': 'sold_properties',
        'properties': sold_properties,
        'MEDIA_URL': settings.MEDIA_URL,
    })



def dashboard(request):
    user = request.user  # get the currently logged-in user

    count_total = PropertyPost.objects.filter(user=user).count()
    count_for_sale = PropertyPost.objects.filter(user=user, sold_status=0).count()
    count_sold = PropertyPost.objects.filter(user=user, sold_status=1).count()

    context = {
        'count_total': count_total,
        'count_for_sale': count_for_sale,
        'count_sold': count_sold,
        'current_page': 'dashboard',
    }

    return render(request, 'seller/dashboard.html', context)  # ✅ Pass full context

@login_required
def billings(request):
    user = request.user
    payments = Payment.objects.filter(user=user).order_by('-created_at')
    return render(request, 'seller/billings.html', {
        'current_page': 'billings',
        'payments': payments,
    })
def seller_settings(request):
    return render(request, 'seller/settings.html', {'current_page': 'seller_settings'})
def post(request):
    return redirect('dashboard')


import logging
import os
import json
import requests
import uuid
from datetime import timezone, datetime
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model, login
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.db import transaction
from django.contrib import messages
from .models import PropertyPost, ListingFee,Payment  # Import models at the top
from decimal import Decimal, InvalidOperation



logger = logging.getLogger(__name__)
User = get_user_model()





@csrf_exempt
def upload_property_files_temp(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method"}, status=400)

    transaction_uuid = request.POST.get("transaction_uuid")
    if not transaction_uuid:
        return JsonResponse({"error": "Missing transaction UUID"}, status=400)

    saved_files = {}
    logger.info(f"📁 Uploaded FILES: {list(request.FILES.keys())}")

    try:
        # === Thumbnail ===
        thumbnail = request.FILES.get("thumbnail")
        if thumbnail:
            # Create directory if it doesn't exist
            thumb_dir = "thumbnails"
            os.makedirs(os.path.join(default_storage.location, thumb_dir), exist_ok=True)
            
            thumb_path = f"{thumb_dir}/{transaction_uuid}_thumbnail_{thumbnail.name}"
            saved_path = default_storage.save(thumb_path, ContentFile(thumbnail.read()))
            saved_files["thumbnail"] = saved_path
            saved_files["thumbnail_name"] = thumbnail.name
            logger.info(f"🖼️ Thumbnail saved at: {saved_path}")

        # === Video ===
        video = request.FILES.get("video")
        if video:
            # Create directory if it doesn't exist
            video_dir = "videos"
            os.makedirs(os.path.join(default_storage.location, video_dir), exist_ok=True)
            
            video_path = f"{video_dir}/{transaction_uuid}_video_{video.name}"
            saved_path = default_storage.save(video_path, ContentFile(video.read()))
            saved_files["video"] = saved_path
            saved_files["video_name"] = video.name
            logger.info(f"🎥 Video saved at: {saved_path}")

        # === Supplementary Images ===
        supp_files = request.FILES.getlist("supplementary_images[]")
        if supp_files:
            # Create directory if it doesn't exist
            supp_dir = "supplementary"
            os.makedirs(os.path.join(default_storage.location, supp_dir), exist_ok=True)
            
            supp_paths = []
            supp_names = []
            for i, img in enumerate(supp_files[:4]):  # Limit to 4 images max
                supp_path = f"{supp_dir}/{transaction_uuid}_supp_{i}_{img.name}"
                saved_path = default_storage.save(supp_path, ContentFile(img.read()))
                supp_paths.append(saved_path)
                supp_names.append(img.name)
                logger.info(f"📸 Supplementary image {i+1} saved at: {saved_path}")

            saved_files["supplementary_images"] = supp_paths
            saved_files["supplementary_names"] = supp_names

        # === Save file paths to session ===
        if not saved_files:
            logger.warning("No files were processed")
            return JsonResponse({"message": "No files to upload"}, status=200)

        session_key = f"property_files_{transaction_uuid}"
        request.session[session_key] = saved_files
        request.session.modified = True
        
        # Ensure session is saved
        try:
            request.session.save()
            logger.info(f"📦 Files saved in session key: {session_key}")
            logger.debug(f"📂 Session content: {request.session.get(session_key)}")
        except Exception as session_error:
            logger.error(f"Session save error: {session_error}")

        return JsonResponse({
            "message": "Files uploaded successfully",
            "files": saved_files,
            "transaction_uuid": transaction_uuid
        })

    except Exception as e:
        logger.error(f"❌ Error while uploading files: {str(e)}", exc_info=True)
        return JsonResponse({
            "error": "File upload failed",
            "details": str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def save_property_after_payment(request):
    try:
        logger.info("=== PAYMENT PROCESSING STARTED ===")
        logger.info(f"Request method: {request.method}")
        logger.info(f"POST data keys: {list(request.POST.keys())}")

        # Authenticate user
        user = None
        if request.user.is_authenticated:
            user = request.user
            logger.info(f"User from session: {user.username} (ID: {user.id})")
        else:
            user_id = request.POST.get('user_id')
            username = request.POST.get('username')
            logger.info(f"Session not authenticated, trying fallback: user_id={user_id}, username={username}")
            try:
                if user_id:
                    user = User.objects.get(id=user_id)
                elif username:
                    user = User.objects.get(username=username)
                if user:
                    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                    logger.info(f"Authenticated fallback user: {user.username}")
            except User.DoesNotExist:
                logger.error("User not found via fallback")

        if not user:
            return JsonResponse({
                "error": "User authentication failed. Please log in again.",
                "redirect_url": "/login/"
            }, status=401)

        data = request.POST
        transaction_uuid = data.get('transaction_uuid')
        transaction_id = data.get('transaction_id')

        if not transaction_uuid:
            return JsonResponse({"error": "Transaction UUID is required"}, status=400)

        logger.info(f"Processing transaction: {transaction_uuid}")

        required_fields = ['purpose', 'category', 'title', 'description', 'address', 'price']
        missing = [field for field in required_fields if not data.get(field)]
        if missing:
            return JsonResponse({"error": f"Missing required fields: {', '.join(missing)}"}, status=400)

        # Convert total_amount to Decimal
        total_amount_str = data.get('total_amount')
        try:
            amount = Decimal(total_amount_str) if total_amount_str else None
        except (InvalidOperation, ValueError):
            logger.error(f"Invalid amount value: {total_amount_str}")
            return JsonResponse({"error": "Invalid amount format."}, status=400)

        payment_verified = True  # Replace with real verification logic if needed
        if not payment_verified:
            return JsonResponse({"error": "Payment verification failed"}, status=400)

        logger.info("✅ Payment verified successfully")

        with transaction.atomic():
            if PropertyPost.objects.filter(transaction_uuid=transaction_uuid).exists():
                logger.info("Property already exists for this transaction UUID")
                return JsonResponse({
                    "success": True,
                    "message": "Property already exists for this transaction",
                    "redirect_url": "/seller/active-properties/"
                }, status=200)

            # Load file paths from session
            session_key = f"property_files_{transaction_uuid}"
            saved_files = request.session.get(session_key, {})
            logger.info(f"📂 Retrieved session data: {saved_files}")

            thumbnail_path = saved_files.get("thumbnail", "")
            video_path = saved_files.get("video", "")
            supp_paths = saved_files.get("supplementary_images", [])

            # ✅ Nepal timezone for payment timestamp
            from datetime import datetime
            import pytz
            from zoneinfo import ZoneInfo
            nepal_tz = ZoneInfo('Asia/Kathmandu')

            payment = Payment.objects.create(
                user=user,
                transaction_uuid=transaction_uuid,
                transaction_id=transaction_id,
                amount=amount,
                status='COMPLETED',
                title=data.get('title'),
                category=data.get('category'),
                purpose=data.get('purpose'),
                created_at=datetime.now(nepal_tz)
            )

            # ✅ PropertyPost (you can use UTC or Nepal time here)
            property_obj = PropertyPost(
                user=user,
                purpose=data.get('purpose'),
                category=data.get('category'),
                title=data.get('title'),
                description=data.get('description'),
                address=data.get('address'),
                price=str(data.get('price')),
                transaction_uuid=transaction_uuid,
                active_status=True,
                sold_status=False,
                posted_at=datetime.now(nepal_tz)  # or use nepal_tz if you prefer
            )

            # Optional fields
            if transaction_id:
                property_obj.transaction_id = transaction_id
            if data.get('latitude'):
                property_obj.latitude = data.get('latitude')
            if data.get('longitude'):
                property_obj.longitude = data.get('longitude')
            if data.get('size'):
                property_obj.size = data.get('size')
            if data.get('sizeUnit'):
                property_obj.size_unit = data.get('sizeUnit')

            # File paths
            if thumbnail_path:
                property_obj.thumbnail_image = thumbnail_path
                logger.info(f"📸 Set thumbnail: {thumbnail_path}")
            if video_path:
                property_obj.video = video_path
                logger.info(f"🎥 Set video: {video_path}")
            if supp_paths:
                property_obj.supplementary_images = ','.join(supp_paths)
                logger.info(f"🖼️ Set supplementary images: {','.join(supp_paths)}")

            property_obj.save()
            logger.info(f"✅ Property created: ID={property_obj.id}")

            # Clear session temp files
            if session_key in request.session:
                del request.session[session_key]
                request.session.modified = True

            return JsonResponse({
                "success": True,
                "message": "Property posted successfully!",
                "property_id": property_obj.id,
                "transaction_uuid": transaction_uuid,
                "redirect_url": "/seller/active-properties/"
            }, status=201)

    except Exception as e:
        logger.exception("💥 Error in save_property_after_payment")
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)

def payment_success(request):
    """Enhanced payment success view with session restoration"""
    try:
        logger.info("=== PAYMENT SUCCESS PAGE ACCESSED ===")
        logger.info(f"User authenticated: {request.user.is_authenticated}")
        logger.info(f"GET parameters: {dict(request.GET)}")
        
        # Get transaction details from URL
        transaction_uuid = request.GET.get('transaction_uuid')
        user_id = request.GET.get('user_id')
        
        # If user is not authenticated but we have user_id, try to restore session
        if not request.user.is_authenticated and user_id:
            try:
                user = User.objects.get(id=user_id)
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                logger.info(f"User session restored for: {user.username}")
                messages.success(request, "Session restored successfully.")
            except User.DoesNotExist:
                logger.error(f"User with ID {user_id} not found")
                messages.error(request, "Session restoration failed.")
        
        # Pass context to template for JavaScript
        context = {
            'transaction_uuid': transaction_uuid,
            'user_id': user_id,
            'current_user_id': request.user.id if request.user.is_authenticated else None,
            'current_username': request.user.username if request.user.is_authenticated else None,
            'payment_success': True,
        }
        
        return render(request, 'seller/add_property.html', context)
        
    except Exception as e:
        logger.error(f"Error in payment_success: {str(e)}")
        messages.error(request, "An error occurred while processing payment success.")
        return render(request, 'seller/add_property.html')


def payment_failed(request):
    """Enhanced payment failure view"""
    try:
        logger.info("=== PAYMENT FAILED PAGE ACCESSED ===")
        logger.info(f"GET parameters: {dict(request.GET)}")
        
        transaction_uuid = request.GET.get('transaction_uuid')
        
        context = {
            'payment_failed': True,
            'transaction_uuid': transaction_uuid,
            'error_message': 'Payment was not completed. Please try again.',
        }
        
        return render(request, 'seller/add_property.html', context)
        
    except Exception as e:
        logger.error(f"Error in payment_failed: {str(e)}")
        return render(request, 'seller/add_property.html')


def get_listing_fee(request):
    """Enhanced listing fee view with better error handling"""
    try:
        logger.info("Getting listing fees...")
        
        if request.method != 'GET':
            logger.error(f"Invalid method: {request.method}")
            return JsonResponse({"error": "Only GET method allowed."}, status=405)
        
        fee = ListingFee.objects.first()
        
        if not fee:
            logger.error("No listing fee found in database")
            return JsonResponse({"error": "Listing fee not found."}, status=404)
        
        response_data = {
            "house_sale": fee.house_sale,
            "land_sale": fee.land_sale,
            "house_rent": fee.house_rent,
            "land_rent": fee.land_rent,
            "apartment": fee.apartment,
        }
        
        logger.info(f"Listing fees retrieved: {response_data}")
        return JsonResponse(response_data)
        
    except Exception as e:
        logger.error(f"Error in get_listing_fee: {str(e)}")
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def check_esewa_transaction(request):
    """Enhanced eSewa transaction checker"""
    try:
        transaction_uuid = request.GET.get('transaction_uuid')
        total_amount = request.GET.get('total_amount')
        product_code = 'EPAYTEST'
        
        if not transaction_uuid or not total_amount:
            return JsonResponse({
                'error': 'Missing required parameters'
            }, status=400)
        
        url = f"https://rc.esewa.com.np/api/epay/transaction/status/?product_code={product_code}&total_amount={total_amount}&transaction_uuid={transaction_uuid}"
        
        import requests
        response = requests.get(url, timeout=30)
        
        logger.info(f"eSewa API response: {response.status_code}")
        
        if response.status_code == 200:
            return JsonResponse(response.json())
        else:
            return JsonResponse({
                'error': f'eSewa API error: {response.status_code}'
            }, status=response.status_code)
            
    except Exception as e:
        logger.error(f"Error checking eSewa transaction: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)


# Utility functions
def verify_esewa_payment(transaction_uuid, total_amount, product_code='EPAYTEST'):
    """Utility function to verify eSewa payment"""
    try:
        import requests
        
        url = f"https://rc.esewa.com.np/api/epay/transaction/status/?product_code={product_code}&total_amount={total_amount}&transaction_uuid={transaction_uuid}"
        
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            return data.get('status') == 'COMPLETE'
        
        return False
        
    except Exception as e:
        logger.error(f"Error verifying eSewa payment: {str(e)}")
        return False
    
    
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def verify_esewa_transaction(request):
    if request.method == "POST":
        data = request.POST
        product_code = data.get("product_code")
        total_amount = data.get("total_amount")
        transaction_uuid = data.get("transaction_uuid")

        url = f"https://rc.esewa.com.np/api/epay/transaction/status/?product_code={product_code}&total_amount={total_amount}&transaction_uuid={transaction_uuid}"
        
        try:
            response = requests.get(url)
            return JsonResponse(response.json())
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)



def ghar_view(request):
    return render(request, 'house.html')


@csrf_exempt
def toggle_sold_status(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            property_id = data.get('property_id')
            sold_status = data.get('sold_status')

            prop = PropertyPost.objects.get(id=property_id)
            prop.sold_status = sold_status
            prop.save()
            return JsonResponse({'status': 'success'})
        except PropertyPost.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Property not found'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'invalid'}, status=405)







from django.http import JsonResponse
from django.http import JsonResponse

def property_locations(request):
    def get_type(category):
        category = category.lower() if category else ''
        if 'house' in category:
            return 'house'
        elif 'land' in category:
            return 'land'
        elif 'rent' in category or 'room' in category or 'flat' in category:
            return 'rent'
        return 'house'

    posts = PropertyPost.objects.filter(
        active_status=True,
        sold_status=0
    )

    data = []
    for post in posts:
        try:
            if not post.latitude or not post.longitude:
                continue  # skip if missing location

            thumbnail_url = ''
            try:
                if post.thumbnail_image:
                    thumbnail_url = request.build_absolute_uri(post.thumbnail_image.url)
            except:
                thumbnail_url = ''

            video_url = ''
            try:
                if post.video:
                    video_url = request.build_absolute_uri(post.video.url)
            except:
                video_url = ''

            # Add user profile picture URL and full name
            profile_picture = ''
            user_name = ''
            try:
                if post.user.userprofile.profile_picture:
                    profile_picture = request.build_absolute_uri(post.user.userprofile.profile_picture.url)
                user_name = post.user.get_full_name() or post.user.username
            except Exception:
                profile_picture = ''
                user_name = post.user.username if post.user else 'User'

            data.append({
                'id': post.id,
                'latitude': float(post.latitude),
                'longitude': float(post.longitude),
                'name': post.title,
                'description': post.description,
                'purpose': getattr(post, 'purpose', ''),
                'category': getattr(post, 'category', ''),
                'address': getattr(post, 'address', ''),
                'size': getattr(post, 'size', ''),
                'price': float(post.price) if post.price else 0,
                'posted': post.posted_at.strftime('%Y-%m-%d') if post.posted_at else '',
                'status': getattr(post, 'status', ''),
                'thumbnail_url': thumbnail_url,
                'type': get_type(getattr(post, 'category', '')),
                'video_url': video_url,  # Added video URL here
                'profile_picture': profile_picture,
                'user_name': user_name,
            })

        except Exception as e:
            print(f"Error processing post {post.id if post else 'unknown'}: {str(e)}")
            continue

    return JsonResponse(data, safe=False)

from django.shortcuts import render, get_object_or_404
from .models import PropertyPost

from django.shortcuts import get_object_or_404, render

def property_detail(request, id):
    property_obj = get_object_or_404(PropertyPost, id=id)

    # Parse supplementary images
    if property_obj.supplementary_images:
        property_obj.supplementary_images_list = [
            img.strip() for img in property_obj.supplementary_images.split(',')
        ]
    else:
        property_obj.supplementary_images_list = []

    context = {
        'property': property_obj,
        'logged_in_user_id': request.user.id
    }

    if request.GET.get('ajax'):
        return render(request, 'includes/property_detail.html', context)
    else:
        return render(request, 'includes/property_detail.html', context)




def shorts_view(request):
    return render(request, 'includes/shorts.html')


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash


@login_required
def edit_profile(request):
    user = request.user
    profile = user.userprofile

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        description = request.POST.get('description', '').strip()
        profile_picture = request.FILES.get('profile_picture')

        print("Full name received:", full_name)

        # Update name
        if full_name:
            name_parts = full_name.split()
            user.first_name = name_parts[0]
            user.last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
            user.save()
            update_session_auth_hash(request, user)  # Session remains valid

        # Update profile
        profile.description = description
        if profile_picture:
            profile.profile_picture = profile_picture
        profile.save()

        messages.success(request, "Profile updated successfully.")
        return redirect('/profile?ajax=1')

    return render(request, 'profile.html')




# views.py
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.utils.timesince import timesince
from django.views.decorators.csrf import csrf_exempt
from .models import ChatMessage
import json
from django.utils import timezone
from django.db.models import Count
@login_required
def get_messages(request, user_id):
    me = request.user
    partner = get_object_or_404(User, pk=user_id)

    # Only messages in this convo and NOT deleted by me
    qs = ChatMessage.objects.filter(
        sender__in=[me, partner],
        receiver__in=[me, partner]
    ).exclude(deleted_by=me).order_by('timestamp')

    # Mark incoming (to me) as seen
    qs.filter(receiver=me, sender=partner, seen=False).update(seen=True)

    def avatar(u):
        try:
            return u.userprofile.profile_picture.url
        except Exception:
            return None

    messages = []
    for m in qs:
        messages.append({
            "id"           : m.id,
            "sender"       : m.sender_id,
            "sender_name"  : m.sender.get_full_name() or m.sender.username,
            "sender_avatar": avatar(m.sender),
            "message"      : m.message,
            "timestamp"    : timezone.localtime(m.timestamp).strftime('%H:%M'),
            "seen"         : m.seen,
            "attachment": m.attachment.url if m.attachment else None,   # ← ADD
        })

    return JsonResponse(messages, safe=False)

@login_required
def get_last_seen(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        if user.last_login:
            last_seen = user.last_login
            return JsonResponse({
                "last_seen": f"Active {timesince(last_seen).split(',')[0]} ago"
            })
        else:
            return JsonResponse({
                "last_seen": "Never active"
            })
    except User.DoesNotExist:
        return JsonResponse({"error": "User not found"}, status=404)

from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

@csrf_exempt
@login_required
@require_POST
def send_message(request):
    try:
        # For form-data (not JSON)
        receiver_id = request.POST.get('receiver')
        message = request.POST.get('message')
        attachment = request.FILES.get('attachment')

        if not receiver_id and not message and not attachment:
            return JsonResponse({"error": "No content to send."}, status=400)

        receiver = User.objects.get(id=receiver_id)

        if receiver.id == request.user.id:
            return JsonResponse({"error": "You cannot message yourself."}, status=400)

        chat_message = ChatMessage.objects.create(
            sender=request.user,
            receiver=receiver,
            message=message or "",
            attachment=attachment if attachment else None
        )

        return JsonResponse({
            "status": "sent",
            "message_id": chat_message.id,
            "timestamp": timezone.localtime(chat_message.timestamp).strftime('%H:%M'),
            "attachment_url": chat_message.attachment.url if chat_message.attachment else None,
            "message": chat_message.message
        })

    except User.DoesNotExist:
        return JsonResponse({"error": "Receiver not found"}, status=404)

@login_required
def message_view(request, receiver_id):
    sender = request.user
    receiver = get_object_or_404(User, id=receiver_id)

    if sender.id == receiver.id:
        # You can render the same page with an error message or redirect with a message
        return render(request, 'includes/message.html', {
            'sender': sender,
            'receiver': receiver,
            'messages': [],
            'error': "You cannot send messages to yourself.",
        })

    if request.method == "POST":
        message_text = request.POST.get("message")
        if message_text:
            ChatMessage.objects.create(
                sender=sender, 
                receiver=receiver, 
                message=message_text
            )
            return redirect('inbox')  # or wherever you want to redirect

    # Get conversation history
    messages = ChatMessage.objects.filter(
        sender__in=[sender, receiver],
        receiver__in=[sender, receiver]
    ).order_by('timestamp')

    return render(request, 'includes/message.html', {
        'sender': sender,
        'receiver': receiver,
        'messages': messages,
    })

@login_required
def inbox_view(request):
    user = request.user
    
    # Get all users who have sent messages to current user or received messages from current user
    sent_messages = ChatMessage.objects.filter(sender=user).values('receiver').distinct()
    received_messages = ChatMessage.objects.filter(receiver=user).values('sender').distinct()
    
    # Get unique conversation partners
    conversation_partners = set()
    for msg in sent_messages:
        conversation_partners.add(msg['receiver'])
    for msg in received_messages:
        conversation_partners.add(msg['sender'])
    
    # Get the actual user objects and latest messages
    conversations = []
    for partner_id in conversation_partners:
        partner = User.objects.get(id=partner_id)
        latest_message = ChatMessage.objects.filter(
            sender__in=[user, partner],
            receiver__in=[user, partner]
        ).order_by('-timestamp').first()
        
        conversations.append({
            'partner': partner,
            'latest_message': latest_message,
        })
    
    # Sort by latest message timestamp
    conversations.sort(key=lambda x: x['latest_message'].timestamp, reverse=True)

    return render(request, 'includes/inbox.html', {
        'user': user,
        'conversations': conversations,
    })

@login_required
def load_first_conversation(request):
    user = request.user

    sent_messages = ChatMessage.objects.filter(sender=user).values('receiver').distinct()
    received_messages = ChatMessage.objects.filter(receiver=user).values('sender').distinct()

    conversation_partners = set()
    for msg in sent_messages:
        conversation_partners.add(msg['receiver'])
    for msg in received_messages:
        conversation_partners.add(msg['sender'])

    if not conversation_partners:
        return JsonResponse({'messages': [], 'partner_id': None})

    first_partner_id = list(conversation_partners)[0]
    partner = get_object_or_404(User, id=first_partner_id)

    messages = ChatMessage.objects.filter(
        sender__in=[user, partner],
        receiver__in=[user, partner]
    ).order_by('timestamp')

    def get_user_avatar(user_obj):
        try:
            if hasattr(user_obj, 'userprofile') and user_obj.userprofile.profile_picture:
                return user_obj.userprofile.profile_picture.url
        except:
            pass
        return None

    return JsonResponse({
        "partner_id": partner.id,
        "partner_name": partner.get_full_name() or partner.username,
        "partner_avatar": get_user_avatar(partner),
        "current_user_avatar": get_user_avatar(user),
        "messages": [
            {
                "sender": msg.sender.id,
                "sender_name": msg.sender.get_full_name() or msg.sender.username,
                "sender_avatar": get_user_avatar(msg.sender),
                "message": msg.message,
                "timestamp": timezone.localtime(msg.timestamp).strftime('%H:%M'),
            } for msg in messages
        ]
    })
    
    
@login_required
def load_messages(request, partner_id):
    """Load all messages for a specific conversation"""
    user = request.user
    partner = get_object_or_404(User, id=partner_id)
    
    # Get all messages between current user and partner
    messages = ChatMessage.objects.filter(
        sender__in=[user, partner],
        receiver__in=[user, partner]
    ).order_by('timestamp')
    
    def get_user_avatar(user_obj):
        try:
            if hasattr(user_obj, 'userprofile') and user_obj.userprofile.profile_picture:
                return user_obj.userprofile.profile_picture.url
        except:
            pass
        return None
    
    messages_data = []
    for msg in messages:
        messages_data.append({
            "sender": msg.sender.id,
            "sender_name": msg.sender.get_full_name() or msg.sender.username,
            "sender_avatar": get_user_avatar(msg.sender),
            "message": msg.message,
            "timestamp": timezone.localtime(msg.timestamp).strftime('%H:%M'),
        })
    
    return JsonResponse(messages_data, safe=False)



 # your model that holds message info

from django.utils import timezone
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib.auth.models import User
from .models import ChatMessage

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth.models import User
from .models import ChatMessage


from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.utils.timesince import timesince

from .models import ChatMessage, UserProfile


def is_user_online(last_seen):
    if not last_seen:
        return False
    return (timezone.now() - last_seen).total_seconds() < 60


from django.db.models import Q
from django.utils.timesince import timesince
from django.db.models import Q
from django.utils.timesince import timesince

@login_required
def get_inbox_updates(request):
    user = request.user

    # Filter out messages deleted by current user
    visible_messages = ChatMessage.objects.exclude(deleted_by=user).filter(
        Q(sender=user) | Q(receiver=user)
    )

    # Partner IDs involved in visible messages
    sent_ids = visible_messages.filter(sender=user).values_list('receiver', flat=True)
    received_ids = visible_messages.filter(receiver=user).values_list('sender', flat=True)
    partner_ids = set(sent_ids).union(set(received_ids))

    conversations = []

    for partner_id in partner_ids:
        try:
            partner = User.objects.get(id=partner_id)
        except User.DoesNotExist:
            continue

        # Only messages not deleted by the current user
        msgs = ChatMessage.objects.exclude(deleted_by=user).filter(
            Q(sender=user, receiver=partner) | Q(sender=partner, receiver=user)
        )

        latest_msg = msgs.order_by('-timestamp').first()
        if not latest_msg:
            continue  # Skip if all messages are deleted

        unread_count = msgs.filter(sender=partner, receiver=user, seen=False).count()

        avatar_url = None
        try:
            if hasattr(partner, 'userprofile') and partner.userprofile.profile_picture:
                avatar_url = partner.userprofile.profile_picture.url
        except:
            pass

        last_seen = getattr(partner.userprofile, 'last_seen', None)
        online_status = is_user_online(last_seen)

        conversations.append({
            'partner_id': partner.id,
            'name': partner.get_full_name() or partner.username,
            'avatar': avatar_url,
            'latest_message': latest_msg.message[:30],
            'timestamp': timezone.localtime(latest_msg.timestamp).isoformat(),
            'unread_count': unread_count,
            'is_online': online_status,
            'last_seen_text': (
                "Online" if online_status else
                f"Active {timesince(last_seen).split(',')[0]} ago" if last_seen else "Offline"
            ),
        })

    # Sort by latest message timestamp
    conversations.sort(key=lambda x: x['timestamp'], reverse=True)

    return JsonResponse({'conversations': conversations})


from django.views.decorators.http import require_POST
@login_required
@require_POST
def mark_seen(request, receiver_id):
    current_user = request.user
    # Mark all messages from receiver_id to current_user as seen
    ChatMessage.objects.filter(
        sender_id=receiver_id,
        receiver=current_user,
        seen=False
    ).update(seen=True)
    return JsonResponse({'status': 'ok'})


# views.py
from django.utils.timesince import timesince
from django.utils import timezone
from .models import UserProfile

@login_required
def get_last_seen(request, user_id):
    try:
        profile = UserProfile.objects.select_related('user').get(user_id=user_id)
    except UserProfile.DoesNotExist:
        return JsonResponse({"error": "User not found"}, status=404)

    now = timezone.now()
    delta = (now - profile.last_seen).total_seconds()

    if delta < 60:
        status = "Online"
    else:
        status = f"Active {timesince(profile.last_seen).split(',')[0]} ago"

    return JsonResponse({"last_seen": status})



# views.py
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import ChatMessage

@login_required
def delete_message(request, message_id):
    try:
        msg = ChatMessage.objects.get(id=message_id)

        # only a participant may hide the message
        if request.user not in (msg.sender, msg.receiver):
            return JsonResponse({'status': 'error', 'message': 'Forbidden'}, status=403)

        # SOFT‑DELETE: hide for this user only
        msg.deleted_by.add(request.user)
        return JsonResponse({'status': 'deleted'})

    except ChatMessage.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Message not found'}, status=404)

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required


from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import ChatMessage

@login_required
def check_new_messages(request):
    user = request.user
    unseen_messages = ChatMessage.objects.filter(receiver=user, seen=False).order_by('-id')
    unseen_count = unseen_messages.count()
    latest_message_id = unseen_messages.first().id if unseen_count > 0 else None

    return JsonResponse({
        'new': unseen_count > 0,
        'count': unseen_count,
        'message_id': str(latest_message_id) if latest_message_id else None,
    })


from django.http import JsonResponse
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import ChatMessage

@login_required
@require_POST
def delete_conversation(request, partner_id):
    user = request.user

    # Select all messages between the user and the partner
    messages = ChatMessage.objects.filter(
        Q(sender=user, receiver_id=partner_id) |
        Q(sender_id=partner_id, receiver=user)
    )

    # Add the current user to the 'deleted_by' field of each message
    for msg in messages:
        msg.deleted_by.add(user)

    return JsonResponse({'status': 'deleted'}, status=200)





from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import PropertyPost, Watchlist

@login_required
def properties(request):
    filter_option = request.GET.get('filter', 'all')

    if filter_option == 'active':
        properties_qs = PropertyPost.objects.filter(active_status=True, sold_status=False).order_by('-posted_at')
    elif filter_option == 'sold':
        properties_qs = PropertyPost.objects.filter(active_status=True, sold_status=True).order_by('-posted_at')
    else:
        properties_qs = PropertyPost.objects.filter(active_status=True).order_by('-posted_at')

    # Supplementary images
    for prop in properties_qs:
        prop.supplementary_images_list = [img.strip() for img in prop.supplementary_images.split(',')] if prop.supplementary_images else []

    # Pagination
    paginator = Paginator(properties_qs, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get active watchlist property IDs for the current user
    active_watchlist_property_ids = set(
        Watchlist.objects.filter(user=request.user, is_active=True)
        .values_list('property_id', flat=True)
    )

    return render(request, 'includes/properties.html', {
        'properties': page_obj,
        'filter_option': filter_option,
        'active_watchlist_property_ids': active_watchlist_property_ids,
    })


from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Watchlist, PropertyPost

@login_required
def toggle_watchlist(request, property_id):
    user = request.user
    try:
        property_obj = PropertyPost.objects.get(id=property_id)
    except PropertyPost.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Property not found.'})

    watchlist_item, created = Watchlist.objects.get_or_create(user=user, property=property_obj)

    if not created:
        # Toggle status
        watchlist_item.is_active = not watchlist_item.is_active
        watchlist_item.save()

    return JsonResponse({
        'success': True,
        'is_active': watchlist_item.is_active,
        'message': 'Watchlist updated.'
    })







from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Watchlist

@login_required
def user_watchlist(request):
    watchlist_items = (
        Watchlist.objects
        .filter(user=request.user, is_active=True)
        .order_by('-id')
        .select_related('property')
    )
    properties = [item.property for item in watchlist_items]

    paginator = Paginator(properties, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Pass paginated page_obj as 'properties' to match template
    return render(request, 'includes/watchlist.html', {
        'properties': page_obj,
    })
    
    
    # views.py

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Watchlist

@login_required
def watchlist_status(request, property_id):
    is_active = Watchlist.objects.filter(user=request.user, property_id=property_id, is_active=True).exists()
    return JsonResponse({'is_active': is_active})









#here we Admin viewsa c


from django.shortcuts import render, redirect
from .models import AdminUser

from django.contrib.auth import authenticate, login

def AdminLogin(request):
    error = ''
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_superuser:
                login(request, user)  # This sets the session
                return redirect('admin_dashboard')
            else:
                error = "Access denied. Not an admin."
        else:
            error = "Invalid username or password."

    return render(request, 'admin/Admin_login.html', {'error': error})

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required   
from django.contrib import messages
from .models import PropertyPost, Watchlist, AdminUser
from django.db.models import Count

from django.shortcuts import redirect

def basepage(request):
    return redirect('dashboard_view')



from datetime import datetime
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from datetime import datetime
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.core.serializers.json import DjangoJSONEncoder
import json

from .models import User, PropertyPost, Payment

@login_required
def dashboard_view(request):
    if not request.user.is_superuser:
        return JsonResponse({'success': False, 'message': 'Permission denied'})
    MIN_VALID_DATE = datetime(1900, 1, 1)


    # Dashboard counts
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    superusers = User.objects.filter(is_superuser=True).count()
    total_payment = Payment.objects.aggregate(total=Sum('amount'))['total'] or 0
    total_property = PropertyPost.objects.count()
    active_properties = PropertyPost.objects.filter(sold_status=0).count()
    sold_properties = PropertyPost.objects.filter(sold_status=1).count()

    # Monthly post data
    monthly_post_data = (
        PropertyPost.objects
        .filter(posted_at__gte=MIN_VALID_DATE)
        .annotate(month=TruncMonth('posted_at'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

   
    recent_posts = (
    PropertyPost.objects
    .select_related('user')
    .filter(posted_at__gte=MIN_VALID_DATE)
    .order_by('-posted_at')[:100]
    .values(
        'id',
        'transaction_uuid',
        'user__username',
        'purpose',
        'category',
        'title',
        'description',
        'address',
        'latitude',
        'longitude',
        'size',
        'size_unit',
        'price',
        'active_status',
        'sold_status',
        'posted_at',
    )
)

    # Monthly sold data
 
    # Monthly payments
    monthly_payment_data = (
        Payment.objects
        .filter(created_at__gte=MIN_VALID_DATE)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )

    # Payment details (adjust fields accordingly)
    payment_details = (
        Payment.objects
        .select_related('user')  # assuming Payment has ForeignKey 'user'
        .values(
            'transaction_id',
            'user__username',
            'amount',
            'status',
            'purpose',
            'category',
            'created_at'
        )
        .order_by('-created_at')[:100]
    )

    context = {
        'total_users': total_users,
        'active_users': active_users,
        'staff_users': staff_users,
        'superusers': superusers,
        'total_payment': total_payment,
        'total_property': total_property,
        'active_properties': active_properties,
        'sold_properties': sold_properties,
        'monthly_post_data_json': json.dumps(list(monthly_post_data), cls=DjangoJSONEncoder),
        
        'monthly_payment_data_json': json.dumps(list(monthly_payment_data), cls=DjangoJSONEncoder),
        'payment_details_json': json.dumps(list(payment_details), cls=DjangoJSONEncoder),
          'recent_posts_json': json.dumps(list(recent_posts), cls=DjangoJSONEncoder)
    }

    return render(request, 'admin/Admin_dashboard.html', context)

    ######################################################################
    ########################### users  Views #############################
    ######################################################################
@login_required
def user_list(request):
    users = User.objects.all().order_by('-date_joined').select_related('userprofile')
    paginator = Paginator(users, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'users': page_obj,
        'page_obj': page_obj,
        'total_users': users.count(),
    }

    return render(request, 'admin/users.html', context)


from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

@login_required
def user_delete(request, user_id):
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)

        if user.id == request.user.id:
            return JsonResponse({'success': False, 'message': 'You cannot delete your own account'})

        try:
            username = user.username
            user.delete()
            return JsonResponse({'success': True, 'message': f'User "{username}" deleted successfully'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'Error deleting user: {str(e)}'})

    return JsonResponse({'success': False, 'message': 'Invalid request method'})



@login_required
def user_edit(request, user_id):
   
    
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # Update user fields
            user.first_name = data.get('first_name', '')
            user.last_name = data.get('last_name', '')
            user.email = data.get('email', '')
            user.is_active = data.get('is_active', False)
            user.is_staff = data.get('is_staff', False)
            user.is_superuser = data.get('is_superuser', False)
            
            user.save()
            
            return JsonResponse({
                'success': True, 
                'message': 'User updated successfully',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'email': user.email,
                    'is_active': user.is_active,
                    'is_staff': user.is_staff,
                    'is_superuser': user.is_superuser,
                    'date_joined': user.date_joined.strftime('%Y-%m-%d %H:%M:%S'),
                    'last_login': user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else 'Never'
                }
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Invalid request method'})

@login_required
def property_listing(request):
    """Display all listings"""
    # Only allow superusers to access listing management
    # if not request.user.is_superuser:
    #     messages.error(request, 'You do not have permission to access this page.')
    #     return redirect('dashboard')
    
    # Get all listings with related user data
    listings = PropertyPost.objects.select_related('user').all().order_by('-posted_at')
    paginator = Paginator(listings, 5)  # 9 per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'listings': page_obj,
         'page_obj': page_obj,
    }

    return render(request, 'admin/property_listing.html', context)


from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404


@require_POST
def listing_delete(request, listing_id):
    try:
        listing = get_object_or_404(PropertyPost, pk=listing_id)
        listing.delete()
        return JsonResponse({'success': True, 'message': 'Listing deleted successfully.'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})



@login_required
def listing_edit_view(request, listing_id):
    """Edit a specific listing"""
    # # Only allow superusers to edit listings
    # if not request.user.is_superuser:
    #     return JsonResponse({'success': False, 'message': 'Permission denied'})
    
    listing = get_object_or_404(PropertyPost, id=listing_id)
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # Update listing fields
            listing.purpose = data.get('purpose', listing.purpose)
            listing.category = data.get('category', listing.category)
            listing.title = data.get('title', listing.title)
            listing.description = data.get('description', listing.description)
            listing.address = data.get('address', listing.address)
            listing.latitude = data.get('latitude', listing.latitude)
            listing.longitude = data.get('longitude', listing.longitude)
            listing.size = data.get('size', listing.size)
            listing.size_unit = data.get('size_unit', listing.size_unit)
            listing.price = data.get('price', listing.price)
            listing.active_status = data.get('active_status', listing.active_status)
            listing.sold_status = data.get('sold_status', listing.sold_status)
            listing.thumbnail_image = data.get('thumbnail_image', listing.thumbnail_image)
            listing.supplementary_images = data.get('supplementary_images', listing.supplementary_images)
            listing.video = data.get('video', listing.video)
            
            listing.save()
            
            return JsonResponse({
                'success': True, 
                'message': 'Listing updated successfully'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Invalid request method'})


@login_required
def view_transaction_admin(request):
    from .models import Payment

    # if not request.user.is_superuser:
    #     messages.error(request, 'You do not have permission to access this page.')
    #     return redirect('dashboard')

    transactions = Payment.objects.all().order_by('-created_at')
    paginator = Paginator(transactions, 9)  # 9 per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'admin/transactions.html', {
                                                      
  'transactions': page_obj,
  'page_obj': page_obj,})



@login_required
def listingfeeedit(request):  # or list_view if you prefer
    # if not request.user.is_superuser:
    #     messages.error(request, 'You do not have permission to access this page.')
    #     return redirect('dashboard')

    fee = ListingFee.objects.first()  # Only one row

    if request.method == 'POST':
        fee.house_sale = request.POST.get('house_sale', fee.house_sale)
        fee.land_sale = request.POST.get('land_sale', fee.land_sale)
        fee.house_rent = request.POST.get('house_rent', fee.house_rent)
        fee.land_rent = request.POST.get('land_rent', fee.land_rent)
        fee.apartment = request.POST.get('apartment', fee.apartment)
        fee.save()
        messages.success(request, 'Listing fees updated successfully.')

    return render(request, 'admin/listing-fee.html', {'fee': fee})



from .forms import SiteSettingForm
from .models import SiteSetting
from django.contrib import messages

def settingss(request):
    setting = SiteSetting.objects.first()  # assuming only one setting record
    if not setting:
        setting = SiteSetting.objects.create()  # create default if none

    if request.method == 'POST':
        form = SiteSettingForm(request.POST, request.FILES, instance=setting)
        if form.is_valid():
            form.save()
            messages.success(request, "Settings updated successfully!")
            return redirect('settingss')  # replace with your url name
    else:
        form = SiteSettingForm(instance=setting)

    context = {
        'form': form,
        'site_logo_url': setting.logo.url if setting.logo else None,
    }
    return render(request, 'admin/setting.html', context)
from django.shortcuts import redirect
from django.contrib.auth import logout


def admin_logout(request):
    logout(request)
    return redirect('admin')  # or wherever you want to redirect
