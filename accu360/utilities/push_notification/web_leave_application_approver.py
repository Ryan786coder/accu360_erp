import daffy
import requests
import json
from daffy import enqueue
import re

def user_id(doc):
    user_email = doc.leave_approver
    user_device_id = daffy.get_all("User", filters= {"email": user_email}, fields=["web_token"])
    return user_device_id

@daffy.whitelist()
def send_notification(doc):
    device_ids = user_id(doc)

    for device_id in device_ids:
        enqueue(process_notification, queue="default", now=False,\
                         device_id=device_id, notification=doc)

def convert_message(message):
    CLEANR = re.compile('<.*?>')
    cleanmessage = re.sub(CLEANR, "",message)
    # cleantitle = re.sub(CLEANR, "",title)
    return cleanmessage

def process_notification(device_id, notification):
    message = notification.leave_type+" for "+str(notification.total_leave_days)+" days"
    title = notification.employee_name+" applied a Leave Application"
    if message:
        message = convert_message(message)
    if title:
        title = convert_message(title)

    url = "https://fcm.googleapis.com/fcm/send"
    body = {
        "to": device_id.web_token,
        "notification": {
            "body": message,
            "title": title
        },
        "data": {
            "extra_information": notification.employee_name
        }
    }

    
    req = requests.post(url=url, data=json.dumps(body), headers={"Authorization": "key=AAAAbrBYhBw:APA91bEYD06L-kuKZDxOxT3vh2U-pWBN4_-FPDBzl2FJEtBdLjYAgZYLge_fuIRDxs-7Nleqd_ppuyD3I_n9zywquNGr9Ae34v4kavaH9BFy91ki9gyMb6igk8b_E-WGjzVHdJeOyekW", \
                                                                "Content-Type": "application/json", \
                                                                "Accept": "application/json"})

