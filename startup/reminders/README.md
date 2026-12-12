# Daily WhatsApp reminders

Three ways to get the day's task on your phone, from easiest to most automatic.

## 1. Calendar alerts (works now, no accounts)
Open the tracker site, go to the **WhatsApp** tab, set your start date and time, and tap
**Download 14-day reminders (.ics)**. Open the file on your phone. Each day gets an alert with that day's task.

## 2. One tap to WhatsApp (works now)
On the same tab, enter your number (country code, digits only) and tap **Send to my WhatsApp now**.
WhatsApp opens with the day's message ready. You press send.

## 3. Fully automatic message every day (needs your own Twilio account)
`send_whatsapp.py` sends the day's message through Twilio's WhatsApp API.

1. Create a Twilio account and open the WhatsApp sandbox (Messaging > Try it out > Send a WhatsApp message).
   Join it by sending the join code from your phone.
2. Test the message text first, nothing is sent:
   ```bash
   python3 startup/reminders/send_whatsapp.py --dry-run --day 1
   ```
3. Send one for real:
   ```bash
   export SPRINT_START=2026-12-14 WHATSAPP_TO=919876543210
   export TWILIO_ACCOUNT_SID=... TWILIO_AUTH_TOKEN=... TWILIO_WHATSAPP_FROM=14155238886
   python3 startup/reminders/send_whatsapp.py
   ```
4. Schedule it: copy `daily-whatsapp.yml.example` to `.github/workflows/` on your default branch and add the
   values as repository secrets and variables.

**Important limits**
- WhatsApp only allows free-form messages within 24 hours of your last message to the number. A message every
  day without you writing first needs an **approved message template**. Create one in Twilio, put its SID in
  `TWILIO_CONTENT_SID`, and the script sends the day's text as the template's variable `{{1}}`.
- Not tested end to end here: this environment has no Twilio account. Only the message text and the error
  handling were tested (`python3 -m unittest test_send_whatsapp`).
- Never commit keys. Use secrets.

Replies are not read automatically. Log your day on the tracker site; that is where your streak is counted.
