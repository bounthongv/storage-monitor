from flask import Flask, render_template
import psutil
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import threading
import logging

app = Flask(__name__)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Email configuration
EMAIL_SENDER = "bounthongv@gmail.com"
EMAIL_PASSWORD = "euld behu lfjb rbyf"
EMAIL_RECEIVER = "bounthongvxy@gmail.com"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
last_alert_time = 0
ALERT_INTERVAL = 3600  # 1 hour cooldown for email alerts
CHECK_INTERVAL = 300   # Check storage every 5 minutes

def send_email_alert(subject, body):
    global last_alert_time
    current_time = time.time()
    if current_time - last_alert_time < ALERT_INTERVAL:
        logger.info("Skipping email alert due to cooldown period.")
        return

    msg = MIMEMultipart()
    msg['From'] = EMAIL_SENDER
    msg['To'] = EMAIL_RECEIVER
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        server.quit()
        last_alert_time = current_time
        logger.info("Email alert sent successfully!")
    except Exception as e:
        logger.error(f"Failed to send email: {e}")

def get_storage_details():
    partitions = psutil.disk_partitions()
    storage_info = []
    for partition in partitions:
        if partition.device.startswith('/dev/loop') or 'snap' in partition.mountpoint:
            continue
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            storage_info.append({
                "device": partition.device,
                "mountpoint": partition.mountpoint,
                "fstype": partition.fstype,
                "total": round(usage.total / (1024 ** 3), 2),
                "used": round(usage.used / (1024 ** 3), 2),
                "free": round(usage.free / (1024 ** 3), 2),
                "percent_used": usage.percent
            })
        except:
            continue
    return storage_info

def check_storage_and_alert():
    while True:
        storage_data = get_storage_details()
        logger.info(f"Background check - Storage data: {storage_data}")
        alert = any(partition["percent_used"] > 80 and partition["mountpoint"] == '/' for partition in storage_data)
        logger.info(f"Background check - Alert condition: {alert}")
        if alert:
            for partition in storage_data:
                if partition["mountpoint"] == '/' and partition["percent_used"] > 80:
                    logger.info(f"Background check - Triggering alert for root partition: {partition['percent_used']}%")
                    subject = f"Storage Alert: Root Partition Usage High on apissrv"
                    body = (f"Warning: The root partition (/) on apissrv is at {partition['percent_used']}% usage.\n"
                            f"Total: {partition['total']} GB, Used: {partition['used']} GB, Free: {partition['free']} GB")
                    send_email_alert(subject, body)
        time.sleep(CHECK_INTERVAL)

# Start the background task
threading.Thread(target=check_storage_and_alert, daemon=True).start()

@app.route('/')
def index():
    storage_data = get_storage_details()
    logger.info(f"Web request - Storage data: {storage_data}")
    alert = any(partition["percent_used"] > 80 and partition["mountpoint"] == '/' for partition in storage_data)
    logger.info(f"Web request - Alert condition: {alert}")
    return render_template('index.html', storage_data=storage_data, alert=alert)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)