from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp

app = FastAPI(title="YouTube Downloader API")

# Next.js থেকে রিকোয়েস্ট রিসিভ করার জন্য CORS এনাবল করা
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class YTRequest(BaseModel):
    url: str

@app.get("/")
def root():
    return {"message": "YouTube Downloader Backend is Running!"}

@app.post("/api/yt-info")
async def get_yt_info(req: YTRequest):
    try:
        if not req.url or ("youtube.com" not in req.url and "youtu.be" not in req.url):
            raise HTTPException(status_code=400, detail="Invalid YouTube URL")

        ydl_opts = {
            'format': 'best',
            'quiet': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(req.url, download=False)
            
            formats = []
            for f in info.get('formats', []):
                # শুধুমাত্র MP4 এবং যেগুলোতে অডিও-ভিডিও দুটোই আছে সেগুলো ফিল্টার করা
                if f.get('ext') == 'mp4' and f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                    formats.append({
                        'resolution': f.get('format_note', 'Unknown Quality'),
                        'url': f.get('url')
                    })
            
            if not formats:
                formats.append({'resolution': 'Best Quality (Auto)', 'url': info.get('url')})
            
            # ডুপ্লিকেট রেজুলেশন বাদ দেওয়া
            unique_formats = list({f['resolution']: f for f in formats}.values())
                
            return {
                "success": True,
                "title": info.get('title', 'Unknown Title'),
                "thumbnail": info.get('thumbnail', ''),
                "formats": unique_formats
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))