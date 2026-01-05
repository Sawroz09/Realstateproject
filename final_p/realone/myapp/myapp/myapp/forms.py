from django import forms
from .models import SiteSetting

class SiteSettingForm(forms.ModelForm):
    class Meta:
        model = SiteSetting
        fields = [
            'brand_name',
            'description',
            'logo',
            'facebook_link',
            'twitter_link',
            'linkedin_link',
            'instagram_link',
            'email',
            'phone_no',
            'address',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'address': forms.Textarea(attrs={'rows': 2}),
        }