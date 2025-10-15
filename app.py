import smtplib
import time
import sys
import csv
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Your Gmail credentials from environment variables
EMAIL = os.getenv('GMAIL_EMAIL')
APP_PASSWORD = os.getenv('GMAIL_APP_PASSWORD')
print(EMAIL, APP_PASSWORD)

# Validate environment variables
if not EMAIL or not APP_PASSWORD:
    print("❌ Error: Missing environment variables!")
    print("Please create a .env file with:")
    print("GMAIL_EMAIL=your-email@gmail.com")
    print("GMAIL_APP_PASSWORD=your-16-character-app-password")
    sys.exit(1)

# Email subject from environment or default
subject = os.getenv('EMAIL_SUBJECT', "(TEST) SPAVe 8.0 - Phase-2 Registration")

# Email delay from environment or default
EMAIL_DELAY = int(os.getenv('EMAIL_DELAY', '2'))

# Read HTML template
def read_html_template():
    try:
        with open('mail.html', 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        print("❌ mail.html file not found!")
        return None

# Read CSV file and send emails one by one
def send_emails_from_csv():
    html_template = read_html_template()
    if not html_template:
        return
    
    success_count = 0
    failed_count = 0
    
    try:
        # Read all rows first
        with open('mails.csv', 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            rows = list(reader)
        
        # Process each row one by one
        for i, row in enumerate(rows, 1):
            if not row['Recipient'] or not row['First name'] or not row['Last name']:
                print(f"⚠️ Skipping row {i}: Missing required data")
                continue
            
            # Skip if email already sent
            if row.get('Email Sent', '').lower() == 'true':
                print(f"⏭️ Skipping row {i}: Email already sent to {row['First name']} {row['Last name']}")
                continue
            
            try:
                print(f"📧 Processing email #{i} for {row['First name']} {row['Last name']} ({row['Recipient']})...", flush=True)
                
                # Personalize the HTML template
                personalized_html = html_template.replace('%fname%', row['First name'])
                personalized_html = personalized_html.replace('%lname%', row['Last name'])
                
                # Create the email
                msg = MIMEMultipart()
                msg['From'] = EMAIL
                msg['To'] = row['Recipient']
                msg['Subject'] = subject
                msg.attach(MIMEText(personalized_html, 'html'))
                
                # Connect to Gmail's SMTP server
                server = smtplib.SMTP('smtp.gmail.com', 587)
                server.starttls()  # Secure the connection
                server.login(EMAIL, APP_PASSWORD)  # Login to your Gmail
                server.send_message(msg)  # Send email
                server.quit()
                
                # Mark as sent in CSV
                row['Email Sent'] = 'true'
                rows[i-1] = row  # Update the row in our list
                
                success_count += 1
                print(f"✅ Email #{i} sent successfully to {row['First name']} {row['Last name']}!", flush=True)
                
                # Update the CSV file
                update_csv_file(rows)
                
                # Add a small delay to avoid rate limiting
                time.sleep(EMAIL_DELAY)  # Wait between emails
                
            except Exception as e:
                failed_count += 1
                print(f"❌ Failed to send email #{i} to {row['First name']} {row['Last name']}: {e}", flush=True)
                # Wait a bit longer if there's an error
                time.sleep(3)
                
    except FileNotFoundError:
        print("❌ mails.csv file not found!")
        return
    except Exception as e:
        print(f"❌ Error reading CSV file: {e}")
        return
    
    print(f"\n📊 Summary:")
    print(f"✅ Successfully sent: {success_count} emails")
    print(f"❌ Failed to send: {failed_count} emails")
    print(f"📧 Total attempts: {success_count + failed_count} emails")

# Function to update CSV file
def update_csv_file(rows):
    try:
        with open('mails.csv', 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['First name', 'Last name', 'Recipient', 'Email Sent']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
    except Exception as e:
        print(f"⚠️ Warning: Could not update CSV file: {e}")

# Run the email sending process
if __name__ == "__main__":
    send_emails_from_csv()
