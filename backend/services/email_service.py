"""
Email service for sending OTP codes and notifications.
Supports multiple email backends: SendGrid (recommended), SMTP, AWS SES.
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import logging

from backend.core.config import settings

logger = logging.getLogger(__name__)

# Try to import SendGrid (optional)
try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail, Email, To, Content
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False
    logger.warning("SendGrid not installed. Install with: pip install sendgrid")


class EmailService:
    """Email service for sending OTP codes and notifications."""
    
    def __init__(self):
        self.provider = settings.EMAIL_PROVIDER
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.FROM_EMAIL
        self.from_name = settings.FROM_NAME
        self.sendgrid_api_key = settings.SENDGRID_API_KEY
    
    def send_otp_email(self, to_email: str, otp_code: str, doctor_name: str) -> bool:
        """
        Send OTP code to doctor's email.
        
        Args:
            to_email: Recipient email address
            otp_code: 6-digit OTP code
            doctor_name: Doctor's name for personalization
            
        Returns:
            True if email sent successfully, False otherwise
        """
        subject = f"Your Login Code - {settings.APP_NAME}"
        
        # HTML email template
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                           color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .otp-code {{ font-size: 32px; font-weight: bold; color: #667eea; 
                            letter-spacing: 8px; text-align: center; padding: 20px; 
                            background: white; border-radius: 8px; margin: 20px 0; }}
                .footer {{ text-align: center; margin-top: 20px; font-size: 12px; color: #666; }}
                .warning {{ color: #e74c3c; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🦷 Doctor Dashboard Login</h1>
                </div>
                <div class="content">
                    <p>Hi Dr. {doctor_name},</p>
                    <p>Your one-time login code is:</p>
                    <div class="otp-code">{otp_code}</div>
                    <p>This code will expire in <strong>5 minutes</strong>.</p>
                    <p class="warning">⚠️ Never share this code with anyone!</p>
                    <p>If you didn't request this code, please ignore this email.</p>
                </div>
                <div class="footer">
                    <p>© 2026 {settings.APP_NAME}. All rights reserved.</p>
                    <p>This is an automated message, please do not reply.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Plain text fallback
        text_content = f"""
        Hi Dr. {doctor_name},
        
        Your one-time login code is: {otp_code}
        
        This code will expire in 5 minutes.
        
        Never share this code with anyone!
        
        If you didn't request this code, please ignore this email.
        
        © 2026 {settings.APP_NAME}
        """
        
        return self._send_email(to_email, subject, html_content, text_content)
    
    def _send_email(
        self, 
        to_email: str, 
        subject: str, 
        html_content: str, 
        text_content: str
    ) -> bool:
        """
        Send email using configured provider (SendGrid, SMTP, or console).
        
        Args:
            to_email: Recipient email
            subject: Email subject
            html_content: HTML body
            text_content: Plain text body
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not settings.EMAIL_ENABLED:
            # Development mode: just log the OTP
            return self._log_email_to_console(to_email, subject, text_content)
        
        # Try SendGrid first if configured
        if self.provider == "sendgrid" and SENDGRID_AVAILABLE and self.sendgrid_api_key:
            return self._send_via_sendgrid(to_email, subject, html_content, text_content)
        
        # Fallback to SMTP
        return self._send_via_smtp(to_email, subject, html_content, text_content)
    
    def _send_via_sendgrid(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str
    ) -> bool:
        """Send email using SendGrid API."""
        try:
            message = Mail(
                from_email=Email(self.from_email, self.from_name),
                to_emails=To(to_email),
                subject=subject,
                plain_text_content=Content("text/plain", text_content),
                html_content=Content("text/html", html_content)
            )
            
            sg = SendGridAPIClient(self.sendgrid_api_key)
            response = sg.send(message)
            
            if response.status_code in [200, 201, 202]:
                logger.info(f"Email sent via SendGrid to {to_email}")
                return True
            else:
                logger.error(f"SendGrid error: {response.status_code} - {response.body}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send email via SendGrid to {to_email}: {str(e)}")
            return False
    
    def _send_via_smtp(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str
    ) -> bool:
        """Send email using SMTP."""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{self.from_name} <{self.from_email}>"
            message["To"] = to_email
            
            # Attach parts
            part1 = MIMEText(text_content, "plain")
            part2 = MIMEText(html_content, "html")
            message.attach(part1)
            message.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(message)
            
            logger.info(f"Email sent via SMTP to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email via SMTP to {to_email}: {str(e)}")
            return False
    
    def _log_email_to_console(
        self,
        to_email: str,
        subject: str,
        text_content: str
    ) -> bool:
        """Log email to console for development."""
        logger.warning(f"EMAIL DISABLED - Logging to console")
        print(f"\n{'='*60}")
        print(f"📧 EMAIL (Development Mode - EMAIL_ENABLED=False)")
        print(f"{'='*60}")
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        
        # Extract OTP from text content
        try:
            otp_line = [line for line in text_content.split('\n') if 'code is:' in line][0]
            otp = otp_line.split('code is:')[1].strip().split()[0]
            print(f"\n🔑 OTP CODE: {otp}")
        except:
            print(f"\nContent:\n{text_content}")
        
        print(f"{'='*60}\n")
        return True


# Global email service instance
email_service = EmailService()
