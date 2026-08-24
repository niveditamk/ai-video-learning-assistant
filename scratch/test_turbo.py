import tempfile
import glob
import re
import yt_dlp

def get_turbo_transcript(url):
    temp_dir = tempfile.mkdtemp()
    ydl_opts = {
        'skip_download': True,
        'writeautomaticsub': True,
        'writesubtitles': True,
        'subtitleslangs': ['en', 'en-US', 'auto'],
        'outtmpl': temp_dir + '/sub.%(ext)s',
        'subtitlesformat': 'vtt',
        'quiet': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.extract_info(url, download=True)
    vtt_files = glob.glob(temp_dir + '/*.vtt')
    if not vtt_files:
        return "No subtitles found."
    
    text = open(vtt_files[0], encoding='utf-8').read()
    lines = text.splitlines()
    
    timestamp_blocks = []
    current_time = "[00:00]"
    seen = set()
    
    for line in lines:
        ts = re.search(r'(\d{2}:\d{2}:\d{2}\.\d{3}|\d{2}:\d{2}\.\d{3})', line)
        if ts:
            parts = ts.group(1).split(':')
            if len(parts) == 3:
                m = int(parts[1])
                s = int(float(parts[2]))
                current_time = f"[{m:02d}:{s:02d}]"
            elif len(parts) == 2:
                m = int(parts[0])
                s = int(float(parts[1]))
                current_time = f"[{m:02d}:{s:02d}]"
        elif line.strip() and not re.search(r'(WEBVTT|Kind:|Language:|NOTE|-->)', line):
            clean = re.sub(r'<[^>]+>', '', line).strip()
            if clean and clean not in seen:
                seen.add(clean)
                timestamp_blocks.append(f"{current_time} {clean}")
                
    return "\n".join(timestamp_blocks)

if __name__ == "__main__":
    t = get_turbo_transcript("https://youtu.be/Ou9j73aWgyE?si=-tWus94Xp9sfdp1W")
    print("Turbo AI Transcript Sample:")
    print(t[:500])
