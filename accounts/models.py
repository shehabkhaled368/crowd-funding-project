from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    regex=r'^(01)[0-2,5]\d{8}$',
    message="Enter a valid Egyptian number such as : 01012345678"
)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=11, validators=[phone_validator], blank=True, null=True)
    image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    email_verified = models.BooleanField(default=False)
# Optional fields
    birth_date = models.DateField(blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True) 

    def __str__(self):
        return self.user.email or self.user.username


from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        instance.profile.save()
