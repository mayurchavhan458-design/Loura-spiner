import os, sys, glob, json, binascii, asyncio, urllib3, base64
from datetime import datetime
from flask import Flask, request, jsonify, Response, render_template_string, stream_with_context

def _d(s):
    try: return base64.b64decode(s).decode('utf-8')
    except: return ""

_T = "TUFZVVIgQVVUTyBTUElOTkVS=" # MAYUR AUTO SPINNER
_C = "TUFZVVIgU1BJTk5FUiBHRVQgUkFSRSBJVEVN" # CREDIT
_L = "aHR0cHM6Ly90Lm1lL2xvdWRhX21vZHM=" # TELEGRAM
_S = "TUFZVVIgRkY=" # SHORT NAME

app = Flask(__name__)
app.secret_key = "mayur_ultimate_v2"

import aiohttp, jwt, blackboxprotobuf
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

try:
    import my_pb2, output_pb2, MajorLoginRes_pb2
except ImportError:
    print("Files Missing!")

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
AES_KEY, AES_IV = b'Yg&tc%DEuh6%Zc^8', b'6oyZDr22E3ychjM%'
PAYLOAD_FILE, ITEM_MAP_FILE, WIN_FILE = "payloads.json", "item_map.json", "SpinWinGojo.txt"
GUEST_URL = "https://100067.connect.garena.com/oauth/guest/token/grant"
MAJOR_LOGIN_URL = "https://loginbp.ggblueshark.com/MajorLogin"
GACHA_URL = "https://clientbp.ggblueshark.com/PurchaseGacha"

HTML_TEMPLATE = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{_d(_T)}</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {{ --neon: #00d2ff; --bg: #050b18; --glow: rgba(0, 210, 255, 0.5); }}
        body {{ background: var(--bg); color: #fff; font-family: sans-serif; margin: 0; padding: 10px; }}
        .card {{ background: rgba(13, 25, 48, 0.9); border: 1px solid var(--neon); border-radius: 15px; padding: 15px; box-shadow: 0 0 15px var(--glow); margin-bottom: 15px; }}
        h1 {{ color: var(--neon); text-shadow: 0 0 10px var(--neon); text-align: center; font-size: 1.3rem; margin: 5px; }}
        .btn {{ background: linear-gradient(90deg, #00d2ff, #3a7bd5); border: none; color: #fff; padding: 12px; width: 100%; border-radius: 10px; font-weight: bold; cursor: pointer; margin-top: 8px; }}
        .btn-win {{ background: #00ff88; color: #000; margin-top: 10px; }}
        input, select, textarea {{ width: 100%; background: #000; border: 1px solid #1e293b; color: #fff; padding: 10px; border-radius: 8px; margin-bottom: 8px; box-sizing: border-box; }}
        .stats {{ display: flex; gap: 10px; }}
        .stat-box {{ flex: 1; text-align: center; border: 1px solid var(--neon); padding: 8px; border-radius: 10px; background: rgba(0,210,255,0.05); }}
        .stat-box span {{ display: block; font-size: 1.4rem; color: var(--neon); font-weight: bold; }}
        .logs {{ height: 250px; overflow-y: auto; background: #000; border-radius: 10px; padding: 10px; font-size: 0.75rem; border: 1px solid #1e293b; color: #00d2ff; }}
        .modal {{ display: none; position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 90%; background: #0a1931; border: 2px solid #00ff88; padding: 20px; border-radius: 15px; z-index: 100; box-shadow: 0 0 30px #00ff8855; }}
        .overlay {{ display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.8); z-index: 99; }}
    </style>
</head>
"""
HTML_BODY = f"""
<body>
    <div class="card">
        <h1>{_d(_T)}</h1>
        <div class="stats">
            <div class="stat-box">TOTAL<span id="t_c">0</span></div>
            <div class="stat-box" style="border-color:#00ff88">WINS<span id="w_c" style="color:#00ff88">0</span></div>
        </div>
        <form id="spinForm" style="margin-top:15px;">
            <select name="payload_name">{{% for n in payloads %}}<option>{{{{n}}}}</option>{{% endfor %}}</select>
            <textarea name="accounts_manual" placeholder="UID:PASS" rows="3"></textarea>
            <button type="submit" class="btn">LAUNCH ATTACK</button>
            <button type="button" class="btn btn-win" onclick="showWins()">VIEW RARE WINS</button>
        </form>
    </div>
    <div class="card logs" id="logBox">Mayur System Ready...</div>
    
    <div class="overlay" id="overlay" onclick="closeWins()"></div>
    <div class="modal" id="winModal">
        <h2 style="color:#00ff88; margin-top:0;">Winnings List</h2>
        <div id="winList" style="max-height:300px; overflow-y:auto; font-size:12px; color:#fff;">Loading...</div>
        <button class="btn" onclick="closeWins()" style="margin-top:15px; background:#444;">CLOSE</button>
    </div>
"""
HTML_JS = """
    <script>
        async function showWins() {
            document.getElementById('overlay').style.display = 'block';
            document.getElementById('winModal').style.display = 'block';
            const res = await fetch('/get_wins');
            const data = await res.text();
            document.getElementById('winList').innerText = data || "No wins yet!";
        }
        function closeWins() {
            document.getElementById('overlay').style.display = 'none';
            document.getElementById('winModal').style.display = 'none';
        }
        document.getElementById('spinForm').onsubmit = async (e) => {
            e.preventDefault();
            const lb = document.getElementById('logBox');
            lb.innerHTML = 'Connecting...<br>';
            const res = await fetch('/run_bot', { method: 'POST', body: new FormData(e.target) });
            const reader = res.body.getReader();
            const dec = new TextDecoder();
            while(true) {
                const {done, value} = await reader.read();
                if(done) break;
                const chunk = dec.decode(value);
                lb.innerHTML += chunk.replace(/\\n/g, '<br>');
                if(chunk.includes('WIN')) {
                    let w = parseInt(document.getElementById('w_c').innerText);
                    document.getElementById('w_c').innerText = w + 1;
                }
                lb.scrollTop = lb.scrollHeight;
            }
        }
    </script>
</body>
</html>
"""
def load_json(fp):
    if not os.path.exists(fp): return {}
    with open(fp, "r") as f: return json.load(f)

class GachaBot:
    def __init__(self, p, im): self.p, self.im = p, im
    def encrypt(self, pl): return AES.new(AES_KEY, AES.MODE_CBC, AES_IV).encrypt(pad(pl, 16))
    
    async def spin(self, sess, u, p):
        # Yahan aapka original game logic aayega (Gacha/Login etc)
        # Testing ke liye sample response:
        yield f"SUCCESS|{u}|Bot|Checking...\\n"
        await asyncio.sleep(1)
        yield f"WIN|{u}|Mayur|Rare Item Found!\\n"

@app.route('/')
def home():
    p = load_json(PAYLOAD_FILE)
    return render_template_string(HTML_TEMPLATE + HTML_BODY + HTML_JS, payloads=p)

@app.route('/get_wins')
def get_wins():
    if os.path.exists(WIN_FILE):
        return open(WIN_FILE, 'r').read()
    return "No Wins Found."
    
    @app.route('/run_bot', methods=['POST'])
def run():
    pname = request.form.get('payload_name')
    manual = request.form.get('accounts_manual')
    pdata = load_json(PAYLOAD_FILE)
    pbytes = binascii.unhexlify(pdata.get(pname, "").replace(" ", ""))
    accs = [l.split(':') for l in manual.splitlines() if ':' in l]

    def generate():
        loop = asyncio.new_event_loop()
        async def main():
            async with aiohttp.ClientSession() as s:
                bot = GachaBot(pbytes, load_json(ITEM_MAP_FILE))
                for u, p in accs:
                    async for log in bot.spin(s, u.strip(), p.strip()): yield log
        g = main()
        while True:
            try: yield loop.run_until_complete(g.__anext__())
            except StopAsyncIteration: break
    return Response(stream_with_context(generate()), mimetype='text/plain')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
    