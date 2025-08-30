import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config.settings import get_settings

class EmailSender:
    def __init__(self):
        self.settings = get_settings()

    def send_password_reset_email(self, to_email: str, reset_link: str, user_name: str = None):
        """Send password reset email using Gmail SMTP"""
        if not all([self.settings.smtp_username, self.settings.smtp_password, self.settings.from_email]):
            raise ValueError("Email configuration is incomplete. Please set SMTP_USERNAME, SMTP_PASSWORD, and FROM_EMAIL in your .env file")

        # Create message
        msg = MIMEMultipart()
        msg['From'] = self.settings.from_email
        msg['To'] = to_email
        msg['Subject'] = "Password Reset - Resume Tailor App"

        # Email body
        greeting = f"Hi {user_name}," if user_name else "Hi,"
        body = f"""
{greeting}

You requested a password reset for your Resume Tailor account.

Click the link below to reset your password:
{reset_link}

This link will expire in 15 minutes for security reasons.

If you didn't request this password reset, please ignore this email.

Best regards,
Resume Tailor Team
        """

        msg.attach(MIMEText(body.strip(), 'plain'))

        try:
            # Create SMTP session
            server = smtplib.SMTP(self.settings.smtp_server, self.settings.smtp_port)
            server.starttls()  # Enable TLS

            # Login to Gmail
            server.login(self.settings.smtp_username, self.settings.smtp_password)

            # Send email
            text = msg.as_string()
            server.sendmail(self.settings.from_email, to_email, text)

            server.quit()
            return True

        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False
