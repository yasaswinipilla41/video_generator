import yt_dlp
import os
import uuid
import glob

def download_audio(youtube_url: str, output_dir: str = "/tmp") -> dict:
    """
    Downloads audio from a YouTube URL and returns the file path and metadata.
    Downloads in native format (webm/m4a) to avoid requiring ffmpeg.
    The OpenAI Whisper API accepts webm, mp4, m4a, wav, mp3 formats directly.
    """
    video_id = str(uuid.uuid4())
    output_path = os.path.join(output_dir, f"{video_id}.%(ext)s")
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': output_path,
        # No postprocessors - skip ffmpeg conversion entirely
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(youtube_url, download=True)
            video_title = info_dict.get('title', 'Unknown Title')
            video_thumbnail = info_dict.get('thumbnail', '')
            video_duration = info_dict.get('duration', 0)
            real_youtube_id = info_dict.get('id', '')
            
            # Determine the actual downloaded file extension
            # yt-dlp fills in the extension in the template after download
            downloaded_ext = info_dict.get('ext', 'webm')
            final_output_path = os.path.join(output_dir, f"{video_id}.{downloaded_ext}")
            
            # Fallback: if the expected file doesn't exist, glob for it
            if not os.path.exists(final_output_path):
                pattern = os.path.join(output_dir, f"{video_id}.*")
                matches = glob.glob(pattern)
                if matches:
                    final_output_path = matches[0]
                else:
                    raise FileNotFoundError(f"Downloaded audio file not found for {video_id}")
            
            return {
                "file_path": final_output_path,
                "title": video_title,
                "thumbnail_url": video_thumbnail,
                "duration": video_duration,
                "youtube_id": real_youtube_id
            }
    except Exception as e:
        raise Exception(f"Failed to download audio: {str(e)}")
