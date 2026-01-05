from .models import SiteSetting

def site_setting_processor(request):
    return {
        'site_setting': SiteSetting.objects.first()
    }