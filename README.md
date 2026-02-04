# YouTube Download Links API

A FastAPI-based service that extracts direct download links from YouTube videos without downloading the content to the server. The API uses `yt-dlp` to fetch available formats and returns direct URLs to YouTube's content delivery network.

## 🌟 Features

- **Direct Links Extraction**: Get direct download URLs from YouTube videos
- **No Server Downloads**: Content is never downloaded to the server
- **Multiple Qualities**: Access video and audio in various formats and resolutions
- **Simple API**: Easy-to-use REST endpoints
- **CORS Enabled**: Ready for frontend integration
- **Detailed Information**: Includes format details, codecs, file sizes, and more
- **Real-time Extraction**: Fresh links every time

## 📋 Prerequisites

- Python 3.7+
- pip (Python package manager)

## 🚀 Installation

1. **Clone or download the project**

2. **Install required packages:**
```bash
pip install fastapi uvicorn yt-dlp
```

3. **Run the application:**
```bash
python main.py
```

The server will start at `http://localhost:8000`

## 🔧 API Endpoints

### `GET /`
Returns API information and available endpoints.

### `GET /extract?url={YOUTUBE_URL}`
Extracts download links from a YouTube video.

**Parameters:**
- `url` (required): YouTube video URL

**Example:**
```bash
curl "http://localhost:8000/extract?url=https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

**Response includes:**
- Video metadata (title, duration, uploader, etc.)
- Available video formats with direct download links
- Available audio formats with direct download links
- Format details (quality, codec, file size, resolution)

### `GET /formats?url={YOUTUBE_URL}`
Lists available formats for a YouTube video (simplified view).

### `GET /health`
Health check endpoint.

## 📖 Usage Examples

### Using cURL
```bash
# Extract download links
curl "http://localhost:8000/extract?url=https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Get available formats
curl "http://localhost:8000/formats?url=https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### Using Python
```python
import requests

url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
api_url = f"http://localhost:8000/extract?url={url}"

response = requests.get(api_url)
data = response.json()

if data['success']:
    video_title = data['video_info']['title']
    print(f"Video: {video_title}")
    
    for video_format in data['formats']['video']:
        print(f"Quality: {video_format['quality']}")
        print(f"Download URL: {video_format['url']}")
        print("-" * 50)
```

### Using JavaScript/Fetch
```javascript
async function getDownloadLinks(youtubeUrl) {
    const apiUrl = `http://localhost:8000/extract?url=${encodeURIComponent(youtubeUrl)}`;
    const response = await fetch(apiUrl);
    const data = await response.json();
    
    if (data.success) {
        // Process the download links
        console.log(data.formats.video);
        console.log(data.formats.audio);
    }
}
```

## 🖥️ Web Interface

The repository includes a simple HTML frontend that provides a user-friendly interface to:
1. Enter YouTube URLs
2. View available formats
3. Download directly from the browser

To use the web interface:
1. Save the provided HTML as `index.html`
2. Open it in a web browser
3. Make sure the API server is running on `http://localhost:8000`

## 📝 Response Format

### Successful Response
```json
{
    "success": true,
    "video_info": {
        "id": "dQw4w9WgXcQ",
        "title": "Video Title",
        "duration": 212,
        "duration_string": "3:32",
        "uploader": "Channel Name",
        "view_count": 12345678,
        "thumbnail": "https://...",
        "webpage_url": "https://youtube.com/watch?v=dQw4w9WgXcQ"
    },
    "formats": {
        "video": [
            {
                "format_id": "137",
                "format_note": "1080p",
                "ext": "mp4",
                "filesize": 12345678,
                "filesize_pretty": "12.34 MiB",
                "resolution": "1920x1080",
                "fps": 30,
                "vcodec": "avc1",
                "acodec": "mp4a",
                "quality": "1080p",
                "type": "video+audio",
                "url": "https://rr2---sn-5hne6nse.googlevideo.com/videoplayback?..."
            }
        ],
        "audio": [
            {
                "format_id": "140",
                "format_note": "medium",
                "ext": "m4a",
                "filesize": 1234567,
                "filesize_pretty": "1.23 MiB",
                "resolution": "audio only",
                "fps": null,
                "vcodec": "none",
                "acodec": "mp4a",
                "quality": "N/A",
                "type": "audio",
                "url": "https://rr2---sn-5hne6nse.googlevideo.com/videoplayback?..."
            }
        ]
    },
    "total_formats": 25
}
```

### Error Response
```json
{
    "detail": "Error message description"
}
```

## 🛡️ Supported YouTube URL Formats

The API supports various YouTube URL formats:
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`
- `https://www.youtube.com/v/VIDEO_ID`
- `https://www.youtube.com/shorts/VIDEO_ID`

## ⚠️ Important Notes

1. **Terms of Service**: This tool is for educational purposes. Respect YouTube's Terms of Service and copyright laws.

2. **Rate Limiting**: YouTube may rate limit requests if you make too many in a short period.

3. **Link Expiry**: Direct download links may expire after some time. Re-extract if links stop working.

4. **Dependencies**: Keep `yt-dlp` updated for best compatibility:
   ```bash
   pip install --upgrade yt-dlp
   ```

5. **Server Requirements**: No special server requirements. Works on any system with Python.

## 🔄 Updating yt-dlp

To ensure compatibility with YouTube's changes, periodically update yt-dlp:
```bash
pip install --upgrade yt-dlp
```

## 🐛 Troubleshooting

### Common Issues

1. **"Video not found or inaccessible"**
   - The video might be private, deleted, or age-restricted
   - Check if the URL is correct
   - Try accessing the video in a browser first

2. **"Invalid YouTube URL"**
   - Ensure the URL follows supported formats
   - Check for typos in the URL

3. **Slow response times**
   - YouTube might be rate limiting
   - Internet connection issues
   - Server resources

4. **Missing formats**
   - Some videos have limited available formats
   - Try different YouTube videos

### Debug Mode
For debugging, you can modify the yt-dlp options in the code:
```python
ydl_opts = {
    'quiet': False,  # Set to False to see verbose output
    'verbose': True,  # Enable verbose logging
}
```

## 📄 License

This project is for educational purposes only. Users are responsible for complying with YouTube's Terms of Service and applicable copyright laws.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📞 Support

For issues, questions, or feature requests:
1. Check the troubleshooting section
2. Ensure all dependencies are updated
3. Open an issue in the repository

## 🔗 Related Projects

- [yt-dlp](https://github.com/yt-dlp/yt-dlp): The core library used for extraction
- [FastAPI](https://fastapi.tiangolo.com/): The web framework
- [YouTube-DL](https://github.com/ytdl-org/youtube-dl): The original inspiration

---

**Disclaimer**: This tool is provided for educational purposes. The developers are not responsible for any misuse. Always respect content creators' rights and YouTube's Terms of Service.
