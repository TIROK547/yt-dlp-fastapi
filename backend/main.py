import json
import re
from typing import Any, Dict, Optional

import yt_dlp
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="YouTube Download Links API",
    description="Extract direct download links from YouTube videos using yt-dlp",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def extract_video_id(url: str) -> Optional[str]:
    """Extract YouTube video ID from various URL formats"""
    patterns = [
        r"(?:youtube\.com\/watch\?v=)([\w-]{11})",
        r"(?:youtu\.be\/)([\w-]{11})",
        r"(?:youtube\.com\/embed\/)([\w-]{11})",
        r"(?:youtube\.com\/v\/)([\w-]{11})",
        r"(?:youtube\.com\/shorts\/)([\w-]{11})",
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_formatted_download_info(formats):
    """Format the download information"""
    download_links = []

    for fmt in formats:
        if not fmt.get("url"):
            continue

        format_info = {
            "format_id": fmt.get("format_id"),
            "format_note": fmt.get("format_note", "N/A"),
            "ext": fmt.get("ext"),
            "filesize": fmt.get("filesize"),
            "filesize_pretty": fmt.get("filesize_string", "N/A"),
            "resolution": fmt.get("resolution", "N/A"),
            "fps": fmt.get("fps"),
            "vcodec": (
                fmt.get("vcodec", "none").split(" ")[0] if fmt.get("vcodec") else "none"
            ),
            "acodec": (
                fmt.get("acodec", "none").split(" ")[0] if fmt.get("acodec") else "none"
            ),
            "quality": f"{fmt.get('height', 'N/A')}p" if fmt.get("height") else "N/A",
        }

        # Determine type (video, audio, or combined)
        if format_info["vcodec"] != "none" and format_info["acodec"] != "none":
            format_info["type"] = "video+audio"
        elif format_info["vcodec"] != "none":
            format_info["type"] = "video"
        elif format_info["acodec"] != "none":
            format_info["type"] = "audio"
        else:
            format_info["type"] = "unknown"

        # Generate direct download URL
        if fmt.get("url"):
            format_info["url"] = fmt["url"]
            download_links.append(format_info)

    return download_links


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "YouTube Download Links API",
        "version": "1.0.0",
        "endpoints": {
            "/extract": "Extract download links from YouTube URL (GET)",
            "/formats": "Get available formats for YouTube video (GET)",
        },
        "usage": "Send a GET request to /extract?url=YOUTUBE_URL",
    }


@app.get("/extract")
async def extract_download_links(
    url: str = Query(..., description="YouTube video URL")
):
    """
    Extract direct download links from a YouTube video

    Parameters:
    - url: YouTube video URL (e.g., https://www.youtube.com/watch?v=dQw4w9WgXcQ)

    Returns:
    - Dictionary containing video info and download links
    """
    try:
        # Extract video ID for additional validation
        video_id = extract_video_id(url)
        if not video_id:
            raise HTTPException(status_code=400, detail="Invalid YouTube URL")

        # Configure yt-dlp to extract info only (no download)
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": False,
            "force_generic_extractor": False,
            "format": "best",  # We'll extract all formats
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract video information
            info = ydl.extract_info(url, download=False)

            if not info:
                raise HTTPException(
                    status_code=404, detail="Video not found or inaccessible"
                )

            # Get video details
            video_info = {
                "id": info.get("id"),
                "title": info.get("title"),
                "description": info.get("description"),
                "duration": info.get("duration"),
                "duration_string": info.get("duration_string"),
                "uploader": info.get("uploader"),
                "uploader_id": info.get("uploader_id"),
                "upload_date": info.get("upload_date"),
                "view_count": info.get("view_count"),
                "like_count": info.get("like_count"),
                "thumbnail": info.get("thumbnail"),
                "webpage_url": info.get("webpage_url"),
            }

            # Get all available formats
            formats = info.get("formats", [])

            # Get formatted download links
            download_links = get_formatted_download_info(formats)

            # Separate audio and video formats
            video_formats = [
                fmt for fmt in download_links if fmt["type"] in ["video", "video+audio"]
            ]
            audio_formats = [fmt for fmt in download_links if fmt["type"] == "audio"]

            # Sort video formats by quality (highest first)
            video_formats.sort(
                key=lambda x: (
                    (
                        -float(x["quality"].replace("p", ""))
                        if x["quality"].replace("p", "").isdigit()
                        else 0
                    ),
                    x.get("fps", 0),
                ),
                reverse=True,
            )

            # Sort audio formats by quality (best first)
            audio_formats.sort(
                key=lambda x: x.get("filesize", 0) if x.get("filesize") else 0,
                reverse=True,
            )

            return {
                "success": True,
                "video_info": video_info,
                "formats": {"video": video_formats, "audio": audio_formats},
                "total_formats": len(video_formats) + len(audio_formats),
            }

    except yt_dlp.utils.DownloadError as e:
        raise HTTPException(
            status_code=400, detail=f"YouTube extraction error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/formats")
async def get_formats(url: str = Query(..., description="YouTube video URL")):
    """
    Get available formats for a YouTube video in a simplified view
    """
    try:
        # Configure yt-dlp
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "listformats": True,  # Only list formats, don't extract
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract format information
            info = ydl.extract_info(url, download=False)

            if not info:
                raise HTTPException(status_code=404, detail="Video not found")

            formats = info.get("formats", [])

            # Simplified format list
            simplified_formats = []
            for fmt in formats:
                simplified = {
                    "format_id": fmt.get("format_id"),
                    "ext": fmt.get("ext"),
                    "resolution": fmt.get("resolution"),
                    "fps": fmt.get("fps"),
                    "filesize": fmt.get("filesize"),
                    "vcodec": "none" if fmt.get("vcodec") == "none" else "yes",
                    "acodec": "none" if fmt.get("acodec") == "none" else "yes",
                }
                simplified_formats.append(simplified)

            return {
                "success": True,
                "video_id": info.get("id"),
                "title": info.get("title"),
                "available_formats": simplified_formats,
                "total_formats": len(simplified_formats),
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "youtube-download-links-api"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
