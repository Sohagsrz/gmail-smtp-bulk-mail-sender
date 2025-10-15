import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import csv
import os
import json
from datetime import datetime
import threading
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

class EmailCampaignGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("📧 IEEE SPAVe 8.0 Email Campaign Manager")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Load environment variables
        load_dotenv()
        
        # Initialize variables
        self.email_data = []
        self.template_content = ""
        self.settings = {
            'gmail_email': os.getenv('GMAIL_EMAIL', ''),
            'gmail_password': os.getenv('GMAIL_APP_PASSWORD', ''),
            'email_subject': os.getenv('EMAIL_SUBJECT', 'SPAVe 8.0 - Phase-2 Registration'),
            'email_delay': int(os.getenv('EMAIL_DELAY', '2')),
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587
        }
        
        # Load saved data
        self.load_template()
        self.load_settings()
        self.load_email_data()
        
        # Create GUI
        self.create_widgets()
        
    def create_widgets(self):
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_email_list_tab()
        self.create_template_tab()
        self.create_settings_tab()
        self.create_send_tab()
        
    def create_email_list_tab(self):
        # Email List Tab
        self.email_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.email_frame, text="📋 Email List")
        
        # Top frame for controls
        top_frame = ttk.Frame(self.email_frame)
        top_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(top_frame, text="📁 Load CSV", command=self.load_csv_file).pack(side='left', padx=5)
        ttk.Button(top_frame, text="💾 Save CSV", command=self.save_csv_file).pack(side='left', padx=5)
        ttk.Button(top_frame, text="➕ Add Email", command=self.add_email).pack(side='left', padx=5)
        ttk.Button(top_frame, text="🗑️ Delete Selected", command=self.delete_selected).pack(side='left', padx=5)
        
        # Search frame
        search_frame = ttk.Frame(top_frame)
        search_frame.pack(side='right')
        ttk.Label(search_frame, text="🔍 Search:").pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_emails)
        ttk.Entry(search_frame, textvariable=self.search_var, width=20).pack(side='left', padx=5)
        
        # Treeview for email list
        columns = ('First Name', 'Last Name', 'Email', 'Status')
        self.email_tree = ttk.Treeview(self.email_frame, columns=columns, show='headings', height=20)
        
        # Configure columns
        for col in columns:
            self.email_tree.heading(col, text=col)
            self.email_tree.column(col, width=200)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(self.email_frame, orient='vertical', command=self.email_tree.yview)
        h_scrollbar = ttk.Scrollbar(self.email_frame, orient='horizontal', command=self.email_tree.xview)
        self.email_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview and scrollbars
        self.email_tree.pack(side='left', fill='both', expand=True, padx=10, pady=5)
        v_scrollbar.pack(side='right', fill='y')
        h_scrollbar.pack(side='bottom', fill='x')
        
        # Status frame
        status_frame = ttk.Frame(self.email_frame)
        status_frame.pack(fill='x', padx=10, pady=5)
        self.status_label = ttk.Label(status_frame, text="Ready")
        self.status_label.pack(side='left')
        
    def create_template_tab(self):
        # Template Tab
        self.template_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.template_frame, text="📝 Email Template")
        
        # Template controls
        template_controls = ttk.Frame(self.template_frame)
        template_controls.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(template_controls, text="📁 Load Template", command=self.load_template_file).pack(side='left', padx=5)
        ttk.Button(template_controls, text="💾 Save Template", command=self.save_template_file).pack(side='left', padx=5)
        ttk.Button(template_controls, text="🔄 Reset to Default", command=self.reset_template).pack(side='left', padx=5)
        
        # Template editor
        editor_frame = ttk.Frame(self.template_frame)
        editor_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        ttk.Label(editor_frame, text="Email Template Editor (Use %fname% and %lname% for personalization):").pack(anchor='w')
        
        self.template_editor = scrolledtext.ScrolledText(
            editor_frame, 
            wrap=tk.WORD, 
            width=80, 
            height=25,
            font=('Consolas', 10)
        )
        self.template_editor.pack(fill='both', expand=True, pady=5)
        
        # Preview frame
        preview_frame = ttk.LabelFrame(editor_frame, text="Preview")
        preview_frame.pack(fill='both', expand=True, pady=5)
        
        self.preview_text = scrolledtext.ScrolledText(
            preview_frame,
            wrap=tk.WORD,
            width=80,
            height=10,
            state='disabled',
            font=('Arial', 9)
        )
        self.preview_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Bind template changes to preview update
        self.template_editor.bind('<KeyRelease>', self.update_preview)
        
    def create_settings_tab(self):
        # Settings Tab
        self.settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_frame, text="⚙️ Settings")
        
        # Create settings notebook
        settings_notebook = ttk.Notebook(self.settings_frame)
        settings_notebook.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Email Settings
        email_settings_frame = ttk.Frame(settings_notebook)
        settings_notebook.add(email_settings_frame, text="📧 Email Settings")
        
        # Gmail Configuration
        gmail_frame = ttk.LabelFrame(email_settings_frame, text="Gmail Configuration")
        gmail_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(gmail_frame, text="Gmail Address:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.gmail_email_var = tk.StringVar(value=self.settings['gmail_email'])
        ttk.Entry(gmail_frame, textvariable=self.gmail_email_var, width=40).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(gmail_frame, text="App Password:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.gmail_password_var = tk.StringVar(value=self.settings['gmail_password'])
        ttk.Entry(gmail_frame, textvariable=self.gmail_password_var, show='*', width=40).grid(row=1, column=1, padx=5, pady=5)
        
        # SMTP Settings
        smtp_frame = ttk.LabelFrame(email_settings_frame, text="SMTP Settings")
        smtp_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(smtp_frame, text="SMTP Server:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.smtp_server_var = tk.StringVar(value=self.settings['smtp_server'])
        ttk.Entry(smtp_frame, textvariable=self.smtp_server_var, width=40).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(smtp_frame, text="SMTP Port:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.smtp_port_var = tk.StringVar(value=str(self.settings['smtp_port']))
        ttk.Entry(smtp_frame, textvariable=self.smtp_port_var, width=40).grid(row=1, column=1, padx=5, pady=5)
        
        # Email Content Settings
        content_frame = ttk.LabelFrame(email_settings_frame, text="Email Content")
        content_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(content_frame, text="Email Subject:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.email_subject_var = tk.StringVar(value=self.settings['email_subject'])
        ttk.Entry(content_frame, textvariable=self.email_subject_var, width=40).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(content_frame, text="Delay Between Emails (seconds):").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.email_delay_var = tk.StringVar(value=str(self.settings['email_delay']))
        ttk.Entry(content_frame, textvariable=self.email_delay_var, width=40).grid(row=1, column=1, padx=5, pady=5)
        
        # Save Settings Button
        ttk.Button(email_settings_frame, text="💾 Save Settings", command=self.save_settings).pack(pady=10)
        
    def create_send_tab(self):
        # Send Tab
        self.send_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.send_frame, text="🚀 Send Emails")
        
        # Send controls
        send_controls = ttk.Frame(self.send_frame)
        send_controls.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(send_controls, text="📧 Send All Unsent", command=self.send_all_emails).pack(side='left', padx=5)
        ttk.Button(send_controls, text="📤 Send Selected", command=self.send_selected_emails).pack(side='left', padx=5)
        ttk.Button(send_controls, text="⏹️ Stop Sending", command=self.stop_sending).pack(side='left', padx=5)
        
        # Progress frame
        progress_frame = ttk.LabelFrame(self.send_frame, text="Progress")
        progress_frame.pack(fill='x', padx=10, pady=5)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill='x', padx=5, pady=5)
        
        self.progress_label = ttk.Label(progress_frame, text="Ready to send")
        self.progress_label.pack(pady=5)
        
        # Log frame
        log_frame = ttk.LabelFrame(self.send_frame, text="Send Log")
        log_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, state='disabled')
        self.log_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Send status
        self.sending = False
        
    def load_csv_file(self):
        """Load CSV file with email data"""
        file_path = filedialog.askopenfilename(
            title="Select CSV File",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    self.email_data = list(reader)
                self.update_email_tree()
                self.log_message(f"Loaded {len(self.email_data)} emails from {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load CSV: {str(e)}")
    
    def save_csv_file(self):
        """Save email data to CSV file"""
        file_path = filedialog.asksaveasfilename(
            title="Save CSV File",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'w', newline='', encoding='utf-8') as file:
                    fieldnames = ['First name', 'Last name', 'Recipient', 'Email Sent']
                    writer = csv.DictWriter(file, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(self.email_data)
                self.log_message(f"Saved {len(self.email_data)} emails to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save CSV: {str(e)}")
    
    def add_email(self):
        """Add new email to the list"""
        dialog = EmailDialog(self.root)
        if dialog.result:
            self.email_data.append(dialog.result)
            self.update_email_tree()
    
    def delete_selected(self):
        """Delete selected emails"""
        selected_items = self.email_tree.selection()
        if not selected_items:
            messagebox.showwarning("Warning", "Please select emails to delete")
            return
        
        if messagebox.askyesno("Confirm", f"Delete {len(selected_items)} selected emails?"):
            # Remove from data (in reverse order to maintain indices)
            for item in reversed(selected_items):
                index = self.email_tree.index(item)
                del self.email_data[index]
            self.update_email_tree()
    
    def filter_emails(self, *args):
        """Filter emails based on search term"""
        search_term = self.search_var.get().lower()
        for item in self.email_tree.get_children():
            self.email_tree.delete(item)
        
        for i, email in enumerate(self.email_data):
            if (search_term in email['First name'].lower() or 
                search_term in email['Last name'].lower() or 
                search_term in email['Recipient'].lower()):
                status = "✅ Sent" if email.get('Email Sent', '').lower() == 'true' else "⏳ Pending"
                self.email_tree.insert('', 'end', values=(
                    email['First name'],
                    email['Last name'],
                    email['Recipient'],
                    status
                ))
    
    def update_email_tree(self):
        """Update the email tree view"""
        for item in self.email_tree.get_children():
            self.email_tree.delete(item)
        
        for email in self.email_data:
            status = "✅ Sent" if email.get('Email Sent', '').lower() == 'true' else "⏳ Pending"
            self.email_tree.insert('', 'end', values=(
                email['First name'],
                email['Last name'],
                email['Recipient'],
                status
            ))
        
        self.status_label.config(text=f"Total: {len(self.email_data)} emails")
    
    def load_template_file(self):
        """Load template from file"""
        file_path = filedialog.askopenfilename(
            title="Select Template File",
            filetypes=[("HTML files", "*.html"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    self.template_content = file.read()
                self.template_editor.delete(1.0, tk.END)
                self.template_editor.insert(1.0, self.template_content)
                self.update_preview()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load template: {str(e)}")
    
    def save_template_file(self):
        """Save template to file"""
        file_path = filedialog.asksaveasfilename(
            title="Save Template File",
            defaultextension=".html",
            filetypes=[("HTML files", "*.html"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                content = self.template_editor.get(1.0, tk.END)
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(content)
                self.template_content = content
                messagebox.showinfo("Success", "Template saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save template: {str(e)}")
    
    def reset_template(self):
        """Reset template to default"""
        default_template = """<!DOCTYPE html>
<html>
<head>
    <title>IEEE SPAVe 8.0</title>
</head>
<body>
    <h2>Dear %fname% %lname%,</h2>
    <p>We hope this email finds you in excellent health and spirit.</p>
    <p>We are delighted to congratulate you on being a selected participant of <strong>IEEE SPAVe 8.0</strong>.</p>
    <p>Please complete your Phase-2 registration.</p>
    <p>Best regards,<br>IEEE AIUB Student Branch</p>
</body>
</html>"""
        self.template_editor.delete(1.0, tk.END)
        self.template_editor.insert(1.0, default_template)
        self.update_preview()
    
    def update_preview(self, *args):
        """Update template preview"""
        content = self.template_editor.get(1.0, tk.END)
        preview_content = content.replace('%fname%', 'John').replace('%lname%', 'Doe')
        
        self.preview_text.config(state='normal')
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(1.0, preview_content)
        self.preview_text.config(state='disabled')
    
    def save_settings(self):
        """Save settings to file"""
        self.settings.update({
            'gmail_email': self.gmail_email_var.get(),
            'gmail_password': self.gmail_password_var.get(),
            'email_subject': self.email_subject_var.get(),
            'email_delay': int(self.email_delay_var.get()),
            'smtp_server': self.smtp_server_var.get(),
            'smtp_port': int(self.smtp_port_var.get())
        })
        
        try:
            with open('settings.json', 'w') as file:
                json.dump(self.settings, file, indent=2)
            messagebox.showinfo("Success", "Settings saved successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")
    
    def send_all_emails(self):
        """Send emails to all unsent recipients"""
        unsent_emails = [email for email in self.email_data if email.get('Email Sent', '').lower() != 'true']
        if not unsent_emails:
            messagebox.showinfo("Info", "All emails have already been sent")
            return
        
        if messagebox.askyesno("Confirm", f"Send emails to {len(unsent_emails)} recipients?"):
            self.start_sending(unsent_emails)
    
    def send_selected_emails(self):
        """Send emails to selected recipients"""
        selected_items = self.email_tree.selection()
        if not selected_items:
            messagebox.showwarning("Warning", "Please select emails to send")
            return
        
        selected_emails = []
        for item in selected_items:
            index = self.email_tree.index(item)
            selected_emails.append(self.email_data[index])
        
        if messagebox.askyesno("Confirm", f"Send emails to {len(selected_emails)} selected recipients?"):
            self.start_sending(selected_emails)
    
    def start_sending(self, emails_to_send):
        """Start sending emails in a separate thread"""
        self.sending = True
        self.progress_var.set(0)
        self.progress_label.config(text=f"Sending {len(emails_to_send)} emails...")
        
        # Start sending in a separate thread
        thread = threading.Thread(target=self.send_emails_thread, args=(emails_to_send,))
        thread.daemon = True
        thread.start()
    
    def send_emails_thread(self, emails_to_send):
        """Send emails in background thread"""
        success_count = 0
        failed_count = 0
        
        try:
            for i, email in enumerate(emails_to_send):
                if not self.sending:
                    break
                
                try:
                    # Update progress
                    progress = (i / len(emails_to_send)) * 100
                    self.root.after(0, lambda p=progress: self.progress_var.set(p))
                    self.root.after(0, lambda: self.progress_label.config(text=f"Sending email {i+1} of {len(emails_to_send)}"))
                    
                    # Send email
                    self.send_single_email(email)
                    
                    # Mark as sent
                    email['Email Sent'] = 'true'
                    success_count += 1
                    
                    self.root.after(0, lambda: self.log_message(f"✅ Sent to {email['First name']} {email['Last name']} ({email['Recipient']})"))
                    
                    # Delay between emails
                    time.sleep(self.settings['email_delay'])
                    
                except Exception as e:
                    failed_count += 1
                    self.root.after(0, lambda: self.log_message(f"❌ Failed to send to {email['First name']} {email['Last name']}: {str(e)}"))
            
            # Update final progress
            self.root.after(0, lambda: self.progress_var.set(100))
            self.root.after(0, lambda: self.progress_label.config(text=f"Completed: {success_count} sent, {failed_count} failed"))
            self.root.after(0, lambda: self.update_email_tree())
            
        except Exception as e:
            self.root.after(0, lambda: self.log_message(f"❌ Error during sending: {str(e)}"))
        
        finally:
            self.sending = False
    
    def send_single_email(self, email):
        """Send a single email"""
        # Create personalized content
        content = self.template_editor.get(1.0, tk.END)
        personalized_content = content.replace('%fname%', email['First name']).replace('%lname%', email['Last name'])
        
        # Create email message
        msg = MIMEMultipart()
        msg['From'] = self.settings['gmail_email']
        msg['To'] = email['Recipient']
        msg['Subject'] = self.settings['email_subject']
        msg.attach(MIMEText(personalized_content, 'html'))
        
        # Send email
        server = smtplib.SMTP(self.settings['smtp_server'], self.settings['smtp_port'])
        server.starttls()
        server.login(self.settings['gmail_email'], self.settings['gmail_password'])
        server.send_message(msg)
        server.quit()
    
    def stop_sending(self):
        """Stop sending emails"""
        self.sending = False
        self.log_message("⏹️ Sending stopped by user")
    
    def log_message(self, message):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
    
    def load_template(self):
        """Load template from file"""
        try:
            with open('mail.html', 'r', encoding='utf-8') as file:
                self.template_content = file.read()
        except FileNotFoundError:
            self.template_content = ""
    
    def load_settings(self):
        """Load settings from file"""
        try:
            with open('settings.json', 'r') as file:
                saved_settings = json.load(file)
                self.settings.update(saved_settings)
        except FileNotFoundError:
            pass
    
    def load_email_data(self):
        """Load email data from CSV"""
        try:
            with open('filter-real-data.csv', 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                self.email_data = list(reader)
        except FileNotFoundError:
            self.email_data = []

class EmailDialog:
    def __init__(self, parent):
        self.result = None
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Add New Email")
        self.dialog.geometry("400x200")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Create form
        ttk.Label(self.dialog, text="First Name:").grid(row=0, column=0, sticky='w', padx=10, pady=5)
        self.first_name_var = tk.StringVar()
        ttk.Entry(self.dialog, textvariable=self.first_name_var, width=30).grid(row=0, column=1, padx=10, pady=5)
        
        ttk.Label(self.dialog, text="Last Name:").grid(row=1, column=0, sticky='w', padx=10, pady=5)
        self.last_name_var = tk.StringVar()
        ttk.Entry(self.dialog, textvariable=self.last_name_var, width=30).grid(row=1, column=1, padx=10, pady=5)
        
        ttk.Label(self.dialog, text="Email Address:").grid(row=2, column=0, sticky='w', padx=10, pady=5)
        self.email_var = tk.StringVar()
        ttk.Entry(self.dialog, textvariable=self.email_var, width=30).grid(row=2, column=1, padx=10, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(self.dialog)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Add", command=self.add_email).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.dialog.destroy).pack(side='left', padx=5)
        
        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def add_email(self):
        """Add email and close dialog"""
        if self.first_name_var.get() and self.last_name_var.get() and self.email_var.get():
            self.result = {
                'First name': self.first_name_var.get(),
                'Last name': self.last_name_var.get(),
                'Recipient': self.email_var.get(),
                'Email Sent': ''
            }
            self.dialog.destroy()
        else:
            messagebox.showwarning("Warning", "Please fill in all fields")

def main():
    root = tk.Tk()
    app = EmailCampaignGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
