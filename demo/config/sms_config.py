from twilio.rest import Client

# Twilio credentials
ACCOUNT_SID = 'YOUR_TWILIO_SID'
AUTH_TOKEN = 'YOUR_TWILIO_AUTH_TOKEN'
FROM_NUMBER = '+1234567890'  # Your Twilio number

client = Client(ACCOUNT_SID, AUTH_TOKEN)

def send_sms(message, customer_number):
    client.messages.create(
        body=message,
        from_=FROM_NUMBER,
        to=customer_number
    )
