import requests

token = "YOUR DISCORD TOKEN"
SEND_MESSAGE_URL = "https://discord.com/api/v9/channels/{channel_id}/messages"
GET_SPECIFIC_MESSAGES = "https://discord.com/api/v9/guilds/{channel_id}/messages/search?author_id={user_id}&sort_by=timestamp&sort_order=desc&offset={offset}"

def send_message(msg: str, channel_id: str):
    URL = SEND_MESSAGE_URL.format(channel_id=channel_id)
    headers = {
        "Authorization": token,
        "Content-Type": "application/json"
    }
    payload = {"content": msg}

    response = requests.post(URL, headers=headers, json=payload, timeout=10)
    response.raise_for_status()

def read_messages_specific(channel_id: str, user_id):
    #We search a max of 75 messages. Change as needed.
    pages_to_search = 75
    headers = {
        "Authorization": token
    }
    has_more = True
    found = ""
    for i in range(pages_to_search):
        URL = GET_SPECIFIC_MESSAGES.format(channel_id=channel_id, user_id=user_id, offset=i)
        response = requests.get(URL, headers=headers)

        if response.status_code == 200:
            data = response.json()
            messages_groups = data.get('messages', [])

            if not messages_groups:
                has_more = False
                break
            for msg_groups in messages_groups:
                for msg in msg_groups:
                    if msg['author']['id'] == user_id:
                        print(f"[{msg['timestamp']}] | {msg['content']}")
                        found += f"[{msg['timestamp']}] | {msg['content']}"
            return found
        elif response.status_code == 429:
            found += "Error: Rate limit. Ignore!"

if __name__ == "__main__":
    read_messages_specific("1433637847629435026","1012923586438234232")