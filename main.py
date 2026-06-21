from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import yt_dlp

app = FastAPI()

# یہ کوڈ آپ کی HTML ویب سائٹ کو بیک اینڈ سے بات کرنے کی اجازت دیتا ہے
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "SnapDown Backend is Running Successfully!"}

@app.get("/api/download")
def download_video(url: str = Query(...), quality: str = Query(...)):
    # صارف کی پسند کے پکسل (Resolution) کے مطابق سیٹنگ
    if quality == "1080":
        fmt = "bestvideo[height<=1080]+bestaudio/best[height<=1080]"
    elif quality == "720":
        fmt = "bestvideo[height<=720]+bestaudio/best[height<=720]"
    elif quality == "480":
        fmt = "bestvideo[height<=480]+bestaudio/best[height<=480]"
    elif quality == "mp3":
        fmt = "bestaudio/best"
    else:
        fmt = "best"

    ydl_opts = {
        'format': fmt,
        'quiet': True,
        'skip_download': True, # ویڈیو سرور پر سیو نہیں ہوگی، ڈائریکٹ صارف کے پاس جائے گی
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            # انٹرنیٹ سے اصل ویڈیو کا ڈاؤن لوڈ لنک نکالنا
            actual_download_url = info.get('url') or info['entries'][0]['url']
            
            # صارف کو فوری طور پر اصل ڈاؤن لوڈ لنک پر بھیج دیں
            return RedirectResponse(url=actual_download_url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error: {str(e)}")
