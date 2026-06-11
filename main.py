from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp

app = FastAPI(title="YouTube Downloader API")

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

        # ⚠️ YouTube এর সিকিউরিটি বাইপাস করার জন্য কিছু অ্যাডভান্সড হেডার
        ydl_opts = {
            'format': 'best',
            'quiet': True,
            'no_warnings': True,
            'nocheckcertificate': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            }
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(req.url, download=False)
            
            formats = []
            for f in info.get('formats', []):
                # ফিল্টারিং একটু শিথিল করা হলো
                if f.get('ext') == 'mp4' and f.get('vcodec') != 'none':
                    resolution = f.get('format_note') or f.get('resolution') or 'Unknown Quality'
                    formats.append({
                        'resolution': f"{resolution}",
                        'url': f.get('url')
                    })
            
            if not formats:
                formats.append({'resolution': 'Default Quality', 'url': info.get('url')})
            
            # ডুপ্লিকেট রেজুলেশন বাদ দেওয়া
            unique_formats = list({f['resolution']: f for f in formats}.values())
                
            return {
                "success": True,
                "title": info.get('title', 'Unknown Title'),
                "thumbnail": info.get('thumbnail', ''),
                "formats": unique_formats
            }
            
    except Exception as e:
        # আসল এররটি ফ্রন্টএন্ডে পাঠানোর ব্যবস্থা
        raise HTTPException(status_code=500, detail=str(e))