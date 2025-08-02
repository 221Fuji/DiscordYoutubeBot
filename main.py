import discord
import re
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import os
from dotenv import load_dotenv

# Discord Bot Token と YouTubeプレイリストID
load_dotenv()  # .env ファイルを読み込む
DISCORD_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
PLAYLIST_ID = "PLW9Z8g4i4Wrc3JbTdF1YqMbM0fsJLkbST"

# 認証スコープ
SCOPES = ["https://www.googleapis.com/auth/youtube"]

# YouTube認証（初回はブラウザが開く）
def get_youtube_service():
    creds = None
    try:
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    except:
        flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
        creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)

youtube = get_youtube_service()

# Discord Bot設定
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

# YouTube URLを抽出する正規表現
YOUTUBE_REGEX = r"(https?://(?:www\.)?(?:youtube\.com/watch\?v=|youtu\.be/)([\w\-]+))"

@client.event
async def on_ready():
    print(f"✅ Bot起動完了: {client.user}")

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    match = re.search(YOUTUBE_REGEX, message.content)
    if match:
        video_id = match.group(2)
        print(f"🎥 YouTubeリンク検出: {video_id}")
        add_to_playlist(video_id)

def add_to_playlist(video_id):
    youtube.playlistItems().insert(
        part="snippet",
        body={
            "snippet": {
                "playlistId": PLAYLIST_ID,
                "resourceId": {
                    "kind": "youtube#video",
                    "videoId": video_id
                }
            }
        }
    ).execute()
    print(f"✅ プレイリストに追加完了: {video_id}")

client.run(DISCORD_TOKEN)