from flask import Flask, Response, request, render_template_string
import requests
from urllib.parse import urljoin

app = Flask(__name__)

HEADERS = {
    "Referer": "https://missav123.com/",
    "Origin": "https://missav123.com",
    "User-Agent": "Mozilla/5.0"
}

CACHE = {}

# ================= UI =================
HTML = """<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>M3U8 Player</title>

<script src="https://cdn.jsdelivr.net/npm/hls.js@latest"></script>

<style>
body {
    background:#0f172a;
    color:white;
    font-family:Arial;
    margin:0;
}
.container {
    padding:10px;
}
video {
    width:100%;
    max-height:60vh;
    border-radius:10px;
    background:black;
}
.controls {
    margin-top:10px;
}
select {
    width:100%;
    padding:12px;
    border:none;
    border-radius:8px;
    background:#1e293b;
    color:white;
}
#log {
    margin-top:10px;
    font-size:12px;
    color:#94a3b8;
}
</style>
</head>

<body>

<div class="container">

<video id="video" controls playsinline></video>

<div class="controls">
<select id="quality"></select>
</div>

<div id="log"></div>

</div>

<script>
const url = new URLSearchParams(location.search).get("url");

const video = document.getElementById("video");
const quality = document.getElementById("quality");

let hls;

function log(msg){
    document.getElementById("log").innerText = msg;
}

if (!url){
    log("No URL provided");
} else {

    const stream = "/stream?url=" + encodeURIComponent(url);

    if (Hls.isSupported()){
        hls = new Hls({
            maxBufferLength: 20,
            maxMaxBufferLength: 40,

            // 🔥 FIX buffer holes
            maxBufferHole: 2,
            lowBufferWatchdogPeriod: 1,

            // retry logic
            fragLoadingMaxRetry: 6,
            fragLoadingRetryDelay: 1000,
            manifestLoadingMaxRetry: 4,
            levelLoadingMaxRetry: 4
        });

        hls.loadSource(stream);
        hls.attachMedia(video);

        hls.on(Hls.Events.MANIFEST_PARSED, (_, data) => {

            quality.innerHTML = "";

            let auto = document.createElement("option");
            auto.value = -1;
            auto.text = "Auto";
            quality.appendChild(auto);

            data.levels.forEach((lvl, i)=>{
                let o = document.createElement("option");
                o.value = i;
                o.text = (lvl.height || "Audio") + "p";
                quality.appendChild(o);
            });

            log("Playing");
            video.play();
        });

        quality.onchange = () => {
            hls.currentLevel = parseInt(quality.value);
        };

        // 🔥 ERROR HANDLING (IMPORTANT)
        hls.on(Hls.Events.ERROR, function(event, data){

            log("Error: " + data.details);

            if (data.fatal) {

                switch(data.type) {

                    case Hls.ErrorTypes.NETWORK_ERROR:
                        log("🔄 Recovering network...");
                        hls.startLoad();
                        break;

                    case Hls.ErrorTypes.MEDIA_ERROR:
                        log("🔄 Recovering media...");
                        hls.recoverMediaError();
                        break;

                    default:
                        log("❌ Cannot recover");
                        hls.destroy();
                        break;
                }
            }
        });

    } else {
        video.src = stream;
    }
}
</script>

</body>
</html>
"""


@app.route("/ui")
def ui():
    return render_template_string(HTML)


# ================= STREAM =================
@app.route("/stream")
def stream():
    target = request.args.get("url")

    try:
        if target in CACHE:
            text = CACHE[target]
        else:
            r = requests.get(target, headers=HEADERS, timeout=10)
            text = r.text
            CACHE[target] = text

        is_master = "#EXT-X-STREAM-INF" in text

        fixed = []

        for line in text.splitlines():
            if line.startswith("#"):
                fixed.append(line)
            elif line.strip():
                full = urljoin(target, line)

                if is_master:
                    fixed.append("/stream?url=" + full)
                else:
                    fixed.append("/seg?url=" + full)
            else:
                fixed.append(line)

        return Response("\n".join(fixed),
                        mimetype="application/vnd.apple.mpegurl")

    except Exception as e:
        return Response(f"# Error: {str(e)}", status=500)


# ================= SEGMENTS =================
@app.route("/seg")
def seg():
    url = request.args.get("url")

    try:
        r = requests.get(
            url,
            headers=HEADERS,
            stream=True,
            timeout=10
        )

        return Response(
            r.iter_content(chunk_size=16384),
            content_type=r.headers.get("Content-Type", "video/mp2t")
        )

    except:
        return Response(status=404)


# ================= RUN =================
app.run(host="0.0.0.0", port=5000)
