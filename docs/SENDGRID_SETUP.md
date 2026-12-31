# SendGrid Email Setup Guide

This guide will help you set up SendGrid for sending OTP emails to doctors.

## 📋 Prerequisites

- A SendGrid account (free tier available)
- A verified sender email address

---

## 🚀 Setup Steps

### 1. Create SendGrid Account

1. Go to [SendGrid](https://sendgrid.com/)
2. Click **"Start for Free"**
3. Sign up with your email
4. Verify your email address
5. Complete the onboarding questionnaire

**Free Tier Includes:**
- 100 emails per day (forever free)
- Perfect for development and small projects

---

### 2. Create API Key

1. Log in to [SendGrid Dashboard](https://app.sendgrid.com/)
2. Go to **Settings** → **API Keys**
3. Click **"Create API Key"**
4. Choose **Full Access** (or restricted with Mail Send permissions)
5. Name it: `dental_appointment_api`
6. Click **"Create & View"**
7. **COPY THE API KEY** (you won't see it again!)

Example API key format:
```
SG.xxxxxxxxxxxxxxxxxxxxxxxx.yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy
```

---

### 3. Verify Sender Email

SendGrid requires you to verify the email address you'll send FROM.

#### Option A: Single Sender Verification (Easiest)

1. Go to **Settings** → **Sender Authentication**
2. Click **"Verify a Single Sender"**
3. Fill in the form:
   - **From Name**: Dental Appointment System
   - **From Email Address**: noreply@yourdomain.com (or your email)
   - **Reply To**: support@yourdomain.com
   - **Company Address**: Your clinic address
4. Click **"Create"**
5. Check your email and click the verification link

#### Option B: Domain Authentication (Production - Recommended)

1. Go to **Settings** → **Sender Authentication**
2. Click **"Authenticate Your Domain"**
3. Follow the DNS setup wizard
4. Add the provided DNS records to your domain registrar
5. Wait for verification (can take up to 48 hours)

**Benefits:**
- Better email deliverability
- Remove "via sendgrid.net" from emails
- Professional appearance

---

### 4. Configure Your Application

Update your `.env` file:

```env
# Email Configuration - SendGrid
EMAIL_ENABLED=True
EMAIL_PROVIDER=sendgrid
SENDGRID_API_KEY=SG.your-api-key-here

# Sender Information (must be verified in SendGrid)
FROM_EMAIL=noreply@yourdomain.com
FROM_NAME=Dental Appointment System

# Optional: Reply-to address
REPLY_TO_EMAIL=support@yourdomain.com
```

---

### 5. Install SendGrid Python Package

```bash
pip install sendgrid
```

Or add to `requirements.txt`:
```
sendgrid>=6.11.0
```

---

## 🧪 Test Email Sending

### Method 1: Using the API

1. Start your server:
```bash
uvicorn backend.main:app --reload
```

2. Go to Swagger docs: http://localhost:8000/docs

3. Test OTP endpoint:
   - Expand `POST /api/v1/auth/doctor/request-otp`
   - Click **"Try it out"**
   - Enter a doctor's email (must be in your database)
   - Click **"Execute"**

4. Check the email inbox!

### Method 2: Test Script

Create `test_email.py`:
```python
import asyncio
from backend.services.email_service import email_service

async def test():
    success = email_service.send_otp_email(
        to_email="your-email@example.com",
        otp_code="123456",
        doctor_name="Test Doctor"
    )
    print(f"Email sent: {success}")

asyncio.run(test())
```

Run:
```bash
python test_email.py
```

---

## 🔍 Troubleshooting

### Issue: "API key does not have permission"

**Solution:**
- Create a new API key with **Full Access** or **Mail Send** permissions
- Replace the old key in `.env`
- Restart your server

### Issue: "The from email does not match a verified Sender Identity"

**Solution:**
- Verify your sender email in SendGrid dashboard
- Make sure `FROM_EMAIL` in `.env` matches exactly
- Wait a few minutes after verification

### Issue: Emails go to spam

**Solutions:**
1. **Authenticate your domain** (see Option B above)
2. **Add SPF/DKIM records** (provided by SendGrid)
3. **Warm up your sending** (start with low volumes)
4. **Avoid spam trigger words** in subject/content

### Issue: "Free tier limit exceeded"

**Solution:**
- Free tier: 100 emails/day
- For more, upgrade to paid plan ($19.95/month for 50k emails)
- Or implement rate limiting on OTP requests

---

## 📊 Monitor Email Activity

### SendGrid Dashboard

1. Go to **Activity** → **Activity Feed**
2. See real-time email delivery status:
   - ✅ **Delivered** - Successfully delivered
   - 📧 **Processed** - Accepted by SendGrid
   - ⏳ **Deferred** - Temporary delay
   - ❌ **Bounced** - Invalid email or full inbox
   - 🚫 **Dropped** - Blocked by SendGrid

### Email Statistics

- Go to **Statistics** → **Overview**
- Track:
  - Delivery rates
  - Open rates (if tracking enabled)
  - Click rates
  - Bounce rates

---

## 🔐 Security Best Practices

1. **Never commit API keys to Git**
   - Use `.env` file (already in `.gitignore`)
   - Use environment variables in production

2. **Rotate API keys regularly**
   - Every 90 days recommended
   - Immediately if compromised

3. **Use restricted API keys**
   - Only grant necessary permissions
   - Separate keys for dev/staging/production

4. **Monitor usage**
   - Set up alerts in SendGrid
   - Watch for unusual spikes

---

## 💰 Pricing (as of 2026)

| Plan | Price | Emails/Month |
|------|-------|--------------|
| **Free** | $0 | 100/day (3,000/month) |
| **Essentials** | $19.95/mo | 50,000 |
| **Pro** | $89.95/mo | 100,000 |
| **Premier** | Custom | Custom |

**Recommendation for this project:**
- **Development**: Free tier (plenty for testing)
- **Production (small clinic)**: Free tier might suffice
- **Production (large clinic)**: Essentials plan

---

## 🌟 Alternative Email Providers

If SendGrid doesn't work for you, try:

### 1. **Mailgun**
- Free: 5,000 emails for 3 months
- Simple API
- Good documentation

### 2. **AWS SES (Simple Email Service)**
- Free: 62,000 emails/month (if on EC2)
- Very cheap: $0.10 per 1,000 emails
- Requires AWS account

### 3. **Postmark**
- Free: 100 emails/month
- Focus on transactional emails
- Excellent deliverability

### 4. **Gmail SMTP** (Not recommended for production)
- Free but limited (500 emails/day)
- Less reliable
- Good for local development only

---

## 📞 Support

- **SendGrid Docs**: https://docs.sendgrid.com/
- **SendGrid Support**: https://support.sendgrid.com/
- **Community Forum**: https://community.sendgrid.com/

---

## ✅ Verification Checklist

Before going to production:

- [ ] SendGrid account created
- [ ] API key generated and saved securely
- [ ] Sender email verified
- [ ] Domain authenticated (recommended)
- [ ] `.env` file configured correctly
- [ ] `sendgrid` package installed
- [ ] Test email sent successfully
- [ ] Email appears professional (not in spam)
- [ ] Rate limiting configured
- [ ] Monitoring set up in SendGrid dashboard

---

**Need help?** Check the troubleshooting section or contact SendGrid support.
