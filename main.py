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

        # ⚠️ YouTube Block Bypass Tricks for Cloud Servers (Render/AWS)
        ydl_opts = {
            'format': 'best',
            'quiet': True,
            'no_warnings': True,
            'nocheckcertificate': True,
            'extractor_args': {
                'youtube': {
                    # ক্লাউড ব্লক এড়াতে Android বা Web ক্লায়েন্ট ব্যবহার করা হচ্ছে
                    'player_client': ['android', 'web']
                }
            },
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            }
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(req.url, download=False)
            
            formats = []
            for f in info.get('formats', []):
                # MP4 ফরম্যাট এবং অডিও+ভিডিও আছে এমনগুলো বের করা
                if f.get('ext') == 'mp4' and f.get('vcodec') != 'none':
                    res_text = f.get('format_note') or f.get('resolution') or 'Unknown Quality'
                    formats.append({
                        'resolution': f"{res_text}",
                        'url': f.get('url')
                    })
            
            if not formats:
                formats.append({'resolution': 'Default Quality', 'url': info.get('url')})
            
            # ডুপ্লিকেট বাদ দেওয়া
            unique_formats = list({f['resolution']: f for f in formats}.values())
                
            return {
                "success": True,
                "title": info.get('title', 'Unknown Title'),
                "thumbnail": info.get('thumbnail', ''),
                "formats": unique_formats
            }
            
    except Exception as e:
        # আসল এররটি ফ্রন্টএন্ডে পাঠানো হচ্ছে
        error_msg = str(e)
        if "Sign in" in error_msg or "bot" in error_msg.lower() or "403" in error_msg:
            error_msg = "YouTube is blocking the Render IP. Please try another video or try again later."
        raise HTTPException(status_code=500, detail=error_msg)
