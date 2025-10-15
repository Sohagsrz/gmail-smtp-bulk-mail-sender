# 📧 IEEE SPAVe 8.0 Email Campaign System

A Python-based email automation system for sending personalized HTML emails to multiple recipients using Gmail SMTP. Perfect for event registrations, announcements, and mass communications.

## ✨ Features

- 📝 **Personalized Emails**: Automatically replaces `%fname%` and `%lname%` placeholders with actual names
- 📊 **CSV Integration**: Reads recipient data from CSV files
- 🎨 **HTML Templates**: Professional email templates with styling
- ✅ **Duplicate Prevention**: Skips already sent emails automatically
- 🔒 **Secure Credentials**: Uses environment variables for sensitive information
- 📈 **Progress Tracking**: Real-time feedback and success/failure reporting
- ⏱️ **Rate Limiting**: Built-in delays to prevent Gmail rate limiting

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.7 or higher
- Gmail account with App Password enabled
- CSV file with recipient data

### 2. Installation

```bash
# Clone or download the project
git clone <your-repo-url>
cd smpt

# Install required packages
pip install python-dotenv
```

### 3. Setup Gmail App Password

1. Go to your Google Account settings
2. Enable 2-Factor Authentication
3. Generate an App Password for "Mail"
4. Save the 16-character password (e.g., `abcd efgh ijkl mnop`)

### 4. Environment Configuration

Create a `.env` file in the project directory:

```env
GMAIL_EMAIL=your-email@gmail.com
GMAIL_APP_PASSWORD=your-16-character-app-password
```

### 5. Prepare Your Data

Create a `mails.csv` file with the following structure:

```csv
First name,Last name,Recipient,Email Sent
John,Doe,john.doe@example.com,
Jane,Smith,jane.smith@example.com,
Bob,Johnson,bob.johnson@example.com,
```

### 6. Customize Email Template

Edit `mail.html` to customize your email content. Use these placeholders:

- `%fname%` - First name
- `%lname%` - Last name

### 7. Run the Email Campaign

**Option A: Command Line Interface**

```bash
python app.py
```

**Option B: Graphical User Interface (Recommended)**

```bash
python gui.py
```

## 📁 Project Structure

```
smpt/
├── app.py              # Command line email sending script
├── gui.py              # Graphical user interface (Recommended)
├── mail.html           # HTML email template
├── mails.csv           # Recipient data (CSV)
├── filter-real-data.csv # Filtered email data (650 recipients)
├── .env                # Environment variables (create this)
├── env.example         # Environment variables template
├── requirements.txt    # Python dependencies
├── .gitignore          # Git ignore file
└── README.md           # This file
```

## 🔧 Configuration

### Environment Variables

| Variable             | Description        | Example                |
| -------------------- | ------------------ | ---------------------- |
| `GMAIL_EMAIL`        | Your Gmail address | `your-email@gmail.com` |
| `GMAIL_APP_PASSWORD` | Gmail App Password | `abcd efgh ijkl mnop`  |

### CSV File Format

The `mails.csv` file must have these columns:

| Column       | Description            | Required            |
| ------------ | ---------------------- | ------------------- |
| `First name` | Recipient's first name | ✅ Yes              |
| `Last name`  | Recipient's last name  | ✅ Yes              |
| `Recipient`  | Email address          | ✅ Yes              |
| `Email Sent` | Status tracking        | ❌ No (auto-filled) |

### Email Template

The `mail.html` file contains your email template. Key features:

- **Placeholders**: Use `%fname%` and `%lname%` for personalization
- **HTML Support**: Full HTML formatting and styling
- **Responsive Design**: Works on desktop and mobile
- **Professional Layout**: Clean, modern email design

## 🖥️ GUI Features

The graphical user interface (`gui.py`) provides a user-friendly way to manage your email campaigns:

### 📋 Email List Management

- **Load/Save CSV files** with recipient data
- **Add/Delete emails** individually
- **Search and filter** recipients
- **View send status** for each email
- **Bulk operations** on selected emails

### 📝 Template Editor

- **Visual template editor** with syntax highlighting
- **Live preview** with sample data
- **Load/Save templates** from files
- **Reset to default** template
- **HTML support** with placeholders (`%fname%`, `%lname%`)

### ⚙️ Settings Configuration

- **Gmail credentials** management
- **SMTP server** configuration
- **Email subject** customization
- **Rate limiting** settings
- **Persistent settings** storage

### 🚀 Email Sending

- **Send all unsent** emails
- **Send selected** emails only
- **Real-time progress** tracking
- **Detailed send logs** with timestamps
- **Stop sending** functionality
- **Background processing** (non-blocking UI)

## 📊 Usage Examples

### GUI Usage (Recommended)

```bash
# Launch the graphical interface
python gui.py
```

### Command Line Usage

```bash
# Send emails to all new recipients
python app.py
```

### Output Example

```
📧 Processing email #1 for John Doe (john.doe@example.com)...
✅ Email #1 sent successfully to John Doe!
📧 Processing email #2 for Jane Smith (jane.smith@example.com)...
✅ Email #2 sent successfully to Jane Smith!

📊 Summary:
✅ Successfully sent: 2 emails
❌ Failed to send: 0 emails
📧 Total attempts: 2 emails
```

### Adding New Recipients

Simply add new rows to your `mails.csv` file:

```csv
First name,Last name,Recipient,Email Sent
John,Doe,john.doe@example.com,true
Jane,Smith,jane.smith@example.com,true
New,Person,new.person@example.com,
Another,Recipient,another@example.com,
```

The script will automatically:

- Skip already sent emails
- Process only new recipients
- Update the CSV with sent status

## 🛠️ Customization

### Changing Email Subject

Edit the `subject` variable in `app.py`:

```python
subject = "Your Custom Subject Here"
```

### Modifying Email Template

Edit `mail.html` to change:

- Content and messaging
- Styling and colors
- Layout and structure
- Placeholders for personalization

### Adjusting Rate Limiting

Modify the delay between emails in `app.py`:

```python
time.sleep(2)  # Wait 2 seconds between emails
```

## 🔒 Security Best Practices

1. **Never commit credentials**: Keep `.env` file in `.gitignore`
2. **Use App Passwords**: Don't use your main Gmail password
3. **Environment Variables**: Store sensitive data in environment variables
4. **Regular Updates**: Keep your Gmail App Password updated

## 🚨 Troubleshooting

### Common Issues

**"Authentication failed"**

- Check your Gmail App Password
- Ensure 2FA is enabled on your Google account
- Verify the email address in `.env`

**"CSV file not found"**

- Ensure `mails.csv` exists in the project directory
- Check file permissions

**"HTML template not found"**

- Ensure `mail.html` exists in the project directory
- Check file encoding (should be UTF-8)

**"Rate limiting errors"**

- Increase the delay between emails
- Check Gmail's sending limits

### Debug Mode

Add debug prints to troubleshoot:

```python
print(f"Debug: Email = {EMAIL}")
print(f"Debug: Template loaded = {len(html_template)} characters")
```

## 📈 Performance Tips

1. **Batch Processing**: Process emails in smaller batches
2. **Rate Limiting**: Use appropriate delays between emails
3. **Error Handling**: Monitor failed sends and retry if needed
4. **CSV Updates**: Regular CSV backups before large campaigns

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🆘 Support

For issues and questions:

1. Check the troubleshooting section
2. Review the documentation
3. Open an issue on GitHub
4. Contact the development team

## 🔄 Version History

- **v1.0.0**: Initial release with basic email functionality
- **v1.1.0**: Added CSV integration and personalization
- **v1.2.0**: Added duplicate prevention and progress tracking
- **v1.3.0**: Added environment variables and security improvements

---

**Made with ❤️ for IEEE AIUB Student Branch**
"# gmail-smtp-bulk-mail-sender" 
