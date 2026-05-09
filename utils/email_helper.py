import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Email Configuration
# For Gmail: Use your email and an 'App Password' (not your regular password)
# Get App Password here: https://myaccount.google.com/apppasswords
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "gurukirankanchan5@gmail.com"
SENDER_PASSWORD = "fsio vjvl oahp qmhn"

def send_email_otp(receiver_email, otp):
    """
    Sends a professional HTML OTP to the driver's registered email address.
    """
    if SENDER_EMAIL == "YOUR_EMAIL@gmail.com":
        print("\n" + "="*50)
        print(f"!!! EMAIL SIMULATION MODE !!!")
        print(f"To: {receiver_email}")
        print(f"OTP: {otp}")
        print("To send real emails, update credentials in utils/email_helper.py")
        print("="*50 + "\n")
        return "simulated"

    subject = f"{otp} is your verification code"
    
    # Professional HTML Email Template
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            .container {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 600px;
                margin: 0 auto;
                padding: 40px;
                background-color: #f8fafc;
                color: #334155;
            }}
            .card {{
                background-color: #ffffff;
                border-radius: 16px;
                padding: 32px;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            }}
            .header {{
                text-align: center;
                margin-bottom: 32px;
            }}
            .logo {{
                color: #2563eb;
                font-size: 24px;
                font-weight: bold;
                text-decoration: none;
            }}
            .otp-container {{
                background-color: #f1f5f9;
                border-radius: 12px;
                padding: 24px;
                text-align: center;
                margin: 32px 0;
            }}
            .otp-code {{
                font-size: 36px;
                font-weight: 800;
                letter-spacing: 8px;
                color: #1e293b;
                margin: 0;
            }}
            .footer {{
                text-align: center;
                font-size: 14px;
                color: #64748b;
                margin-top: 32px;
            }}
            .divider {{
                height: 1px;
                background-color: #e2e8f0;
                margin: 24px 0;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="card">
                <div class="header">
                    <div class="logo">AI Ambulance System</div>
                </div>
                
                <h2>Verification Code</h2>
                <p>Hello,</p>
                <p>We received a request to reset your password. Use the following code to verify your identity. This code will expire in <b>5 minutes</b>.</p>
                
                <div class="otp-container">
                    <p class="otp-code">{otp}</p>
                </div>
                
                <p>If you didn't request this code, you can safely ignore this email. Someone else might have typed your email address by mistake.</p>
                
                <div class="divider"></div>
                
                <div class="footer">
                    &copy; {datetime.now().year} AI Ambulance System Team<br>
                    Providing Life-Saving Technology
                </div>
            </div>
        </div>
    </body>
    </html>
    """

    msg = MIMEMultipart('alternative')
    msg['From'] = f"AI Ambulance System <{SENDER_EMAIL}>"
    msg['To'] = receiver_email
    msg['Subject'] = subject
    
    msg.attach(MIMEText(html_content, 'html'))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, receiver_email, text)
        server.quit()
        print(f"SUCCESS: Email OTP sent to {receiver_email}")
        return True
    except Exception as e:
        print(f"SYSTEM ERROR sending Email: {e}")
        return False

