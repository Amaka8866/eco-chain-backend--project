from .models import OTPVerification

def send_otp_email(user):
    otp = OTPVerification.objects.create(user=user)

    
    print(f"OTP for {user.email}: {otp.otp_code}")