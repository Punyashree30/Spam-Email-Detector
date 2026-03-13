import pandas as pd
import os

spam_emails = [
    "Congratulations! You've won a $1,000 Walmart gift card. Click here to claim now!",
    "URGENT: Your account has been compromised. Verify your identity immediately at secure-login.xyz",
    "FREE iPhone 15 Pro! You've been selected. Limited time offer. Click to claim your prize!",
    "Make $5000 per week working from home! No experience needed. Start today!",
    "Your PayPal account is limited. Please verify your information to restore access.",
    "Hot singles in your area want to meet you! Click here to view profiles.",
    "WINNER! You have been selected for our weekly lottery draw. Claim your £500,000 now.",
    "Buy cheap medications online. No prescription needed. 90% discount!",
    "Increase your credit score instantly! Bad credit? No problem! Apply now.",
    "You have a pending package delivery. Confirm your address to receive it.",
    "Earn money fast! Join our affiliate program and make thousands weekly.",
    "WARNING: Your computer has a virus! Call 1-800-FAKE-HELP immediately.",
    "Exclusive offer just for you! Get rich quick with our proven system.",
    "Your bank account will be closed unless you verify your details now.",
    "Act now! Limited time offer. Buy 1 get 10 free. Click here!",
    "Congratulations, you are our lucky winner this week. Claim your cash prize.",
    "FINAL NOTICE: Your subscription has expired. Renew now to avoid service interruption.",
    "You have been pre-approved for a $50,000 loan. No credit check required!",
    "Make money online from home! Earn $500 daily with our simple system.",
    "Your email has won the international lottery. Contact us to claim $1,000,000.",
    "Special promotion! Lose 30 pounds in 30 days with our miracle pill.",
    "You owe taxes. Pay immediately to avoid arrest. Call IRS now.",
    "Nigerian prince needs your help to transfer $10 million. You get 30%.",
    "Cheap Rolex watches! 95% off retail price. Order now while stocks last.",
    "Your account shows suspicious activity. Verify now or lose access forever.",
    "FREE GIFT! Complete this survey to receive your Amazon voucher worth $500.",
    "Investment opportunity! Double your money in 24 hours guaranteed.",
    "Dating site: 50 women want to chat with you. Sign up free today!",
    "URGENT reply needed. Shipment on hold. Pay $2.99 to release your package.",
    "Pharmacy online. Buy Viagra, Cialis without prescription. Lowest prices!",
    "You qualified for a cash advance. Get up to $5,000 deposited today.",
    "Claim your free trial now! No credit card needed. Cancel anytime.",
    "Work from home opportunity. Earn $3,000 weekly stuffing envelopes.",
    "Your Microsoft account has been hacked. Reset your password immediately.",
    "Exclusive members only deal. Click to unlock your secret discount.",
    "Win a cruise for two! Enter our sweepstakes now. No purchase necessary.",
    "ALERT: Unusual sign-in detected. Secure your account now.",
    "Buy followers, likes and views for your social media. Cheap prices!",
    "Get a free credit report! See your score instantly. Sign up now.",
    "Limited offer: Solar panels free installation. Save 100% on energy bills.",
]

safe_emails = [
    "Hi John, just wanted to confirm our meeting tomorrow at 3 PM. Let me know if that works for you.",
    "Please find attached the quarterly report for your review. Let me know if you have any questions.",
    "Your order #12345 has been shipped and will arrive by Thursday. Track your package here.",
    "Reminder: Team standup meeting is scheduled for Monday at 10 AM in Conference Room B.",
    "Thank you for your application. We will review it and get back to you within 5 business days.",
    "Hi, I hope you're doing well. Just checking in to see if you received my previous email.",
    "Your monthly statement is now available. Log in to view your account details.",
    "The project deadline has been extended to next Friday. Please update your schedules accordingly.",
    "Happy birthday! Wishing you a wonderful day filled with joy and happiness.",
    "Please review the attached document and provide your feedback by end of day.",
    "Your appointment with Dr. Smith is confirmed for March 15th at 2:30 PM.",
    "The meeting agenda for tomorrow has been updated. Please see the attached document.",
    "Thank you for attending our webinar. Here is the recording link for your reference.",
    "Your password was successfully changed. If you did not make this change, contact support.",
    "The library book you requested is now available for pickup.",
    "Reminder: Your car insurance renewal is due next month. Review your policy details.",
    "We noticed you left items in your cart. Complete your purchase at your convenience.",
    "Your flight to New York is confirmed. Check-in opens 24 hours before departure.",
    "The annual company picnic is scheduled for July 20th. RSVP by July 10th.",
    "Hi, attached are the meeting notes from yesterday's discussion. Please review.",
    "Your subscription to the newsletter has been confirmed. Enjoy our weekly updates.",
    "The IT department will be performing maintenance this weekend from 2 AM to 6 AM.",
    "Congratulations on completing the training course! Your certificate is attached.",
    "Please submit your timesheet by Friday 5 PM for payroll processing.",
    "The new version of our software has been released with bug fixes and improvements.",
    "Your feedback has been received. We appreciate you taking the time to share your thoughts.",
    "Lunch meeting rescheduled to 1 PM tomorrow. Same location, Cafe Bistro on Main Street.",
    "Here is the invoice for services rendered in February. Payment due in 30 days.",
    "The book club meeting this Thursday will discuss chapters 10 through 15.",
    "Your package from Amazon was delivered to your front door at 2:45 PM today.",
    "Please complete the employee satisfaction survey by end of this week.",
    "The project proposal has been approved. We can begin work next Monday.",
    "Your gym membership renewal is due soon. No action needed if you wish to continue.",
    "Faculty meeting postponed to next week due to the holiday schedule.",
    "I wanted to follow up on our conversation last week about the marketing strategy.",
    "The quarterly budget review meeting is scheduled for the first Monday of next month.",
    "Your tax documents are ready for download in your account portal.",
    "The office will be closed on Friday for the public holiday. Enjoy the long weekend!",
    "Hi team, please review the updated project timeline and share any concerns by Wednesday.",
    "Your application for the scholarship has been received. Results will be announced in April.",
]

data = []
for email in spam_emails:
    data.append({'label': 'spam', 'text': email})
for email in safe_emails:
    data.append({'label': 'ham', 'text': email})

df = pd.DataFrame(data)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

output_path = os.path.join(os.path.dirname(__file__), 'spam.csv')
df.to_csv(output_path, index=False)
print(f"Dataset created with {len(df)} samples")
print(f"Spam: {len(df[df['label']=='spam'])}, Safe: {len(df[df['label']=='ham'])}")