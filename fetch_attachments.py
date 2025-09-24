import email
import imaplib
import os

# --- PASTE YOUR CREDENTIALS HERE ---
EMAIL_ACCOUNT = "codelancer77@gmail.com"
APP_PASSWORD = "whtk ultc yfzz lecl"
IMAP_SERVER = "imap.gmail.com"

# --- CONFIGURATION ---
SAVE_DIRECTORY = "../webapp/public/documents"
MAILBOXES_TO_CHECK = ["inbox", "[Gmail]/Spam"] 
ADVERTISEMENT_KEYWORDS = ["promotion", "offer", "sale", "unsubscribe", "discount", "newsletter"]

# --- SCRIPT START ---
try:
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_ACCOUNT, APP_PASSWORD)
    print("✅ Login successful.")

    for mailbox in MAILBOXES_TO_CHECK:
        try:
            status, messages_count = mail.select(mailbox)
            if status != 'OK':
                print(f"❌ Could not select mailbox {mailbox}. Skipping.")
                continue
            
            print(f"\n🔎 Checking mailbox: '{mailbox}'...")

            status, messages = mail.search(None, 'UNSEEN')
            if status != 'OK':
                print(f"-> No messages to search in {mailbox}.")
                continue

            email_ids = messages[0].split()
            print(f"-> Found {len(email_ids)} unread emails.")

            for email_id in email_ids:
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        
                        # --- THIS IS THE FIX ---
                        # Handle emails that have no subject line
                        subject = msg['subject'] if msg['subject'] else "" 
                        
                        if any(keyword in subject.lower() for keyword in ADVERTISEMENT_KEYWORDS):
                            print(f"  - Skipping advertisement: '{subject}'")
                            continue

                        for part in msg.walk():
                            if part.get_content_maintype() == 'application' and part.get_filename():
                                filename = part.get_filename()
                                if filename.lower().endswith((".pdf", ".docx", ".txt")):
                                    filepath = os.path.join(SAVE_DIRECTORY, filename)
                                    with open(filepath, 'wb') as f:
                                        f.write(part.get_payload(decode=True))
                                    print(f"  - ✅ SUCCESS: Saved attachment '{filename}'")
        except Exception as e:
            print(f"An error occurred in mailbox {mailbox}: {e}")

    mail.logout()
except Exception as e:
    print(f"A critical error occurred: {e}")