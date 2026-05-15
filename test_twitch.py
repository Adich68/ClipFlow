from dotenv import load_dotenv
load_dotenv()
import os
import requests

resp = requests.post("https://id.twitch.tv/oauth2/token", params={
    "client_id": os.getenv("TWITCH_CLIENT_ID"),
    "client_secret": os.getenv("TWITCH_CLIENT_SECRET"),
    "grant_type": "client_credentials"
})
token = resp.json()["access_token"]

headers = {
    "Client-ID": os.getenv("TWITCH_CLIENT_ID"),
    "Authorization": f"Bearer {token}"
}
params = {
    "broadcaster_id": "207813352",
    "first": 5
}
r = requests.get("https://api.twitch.tv/helix/clips", headers=headers, params=params)
print("Status:", r.status_code)
data = r.json()
print("Clips found:", len(data.get("data", [])))
for c in data.get("data", []):
    print(c["id"], "-", c["title"], "-", c["view_count"], "views")
    from src.downloader import download_clip

# Use the first clip from the results
test_clip = data["data"][0]
print("\nDownloading:", test_clip["title"])
path = download_clip(test_clip, output_dir="downloads")
print("Saved to:", path)
from src.editor import add_captions

path = add_captions("downloads/AgitatedDelightfulArmadilloWOOP.mp4", output_dir="edited")
print("Captioned video:", path)
from src.titler import generate_title

title, description = generate_title(
    clip_title="Hasan gets left with a 50/50 with AOC and Ilhan Omar",
    transcript_path="edited/AgitatedDelightfulArmadilloWOOP.srt",
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY")
)
print("Title:", title)
print("Description:", description)
