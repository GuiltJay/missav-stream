🎬 MissAV Stream

A lightweight Flask-based proxy player to stream protected .m3u8 videos with custom headers (Referer/Origin), enabling smooth playback in browser using HLS.js.


---

🚀 Features

▶️ Play .m3u8 streams directly

🎚 Quality selector (Auto / 720p / 480p)

🔁 Supports master & media playlists

⚡ Fast proxy streaming

📱 Mobile-friendly UI



---

📦 Installation

pip install -r requirements.txt


---

▶️ Run

python main.py

Open:

http://127.0.0.1:5000/ui?url=YOUR_M3U8_LINK


---

🌐 Deploy (Render)

Start command:

gunicorn -w 2 -k gthread --threads 4 main:app


---

🧠 TODO

[ ] Build JavDB API scraper

[ ] Extract M3U8 from JavDB pages

[ ] Direct playback from JavDB URL



---

⚠️ Disclaimer

For educational purposes only.
