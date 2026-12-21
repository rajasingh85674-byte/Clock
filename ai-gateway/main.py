def handle_ai_prompt(prompt: str, model: str = "gemini-flash-latest") -> str:
    try:
        from ai_bridge import run_ai
        return run_ai(prompt, model=model)
    except Exception as e:
        return f"AI_ERROR: {e}"

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.request
import os

class SimpleProxy(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/ai":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8", "ignore") if length else "{}"
            data = json.loads(body or "{}")
            reply = handle_ai_prompt(data.get("prompt", ""), data.get("model", "gemini-flash-latest"))
            out = json.dumps({"reply": reply}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(out)
            return
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            req_json = json.loads(post_data.decode('utf-8'))
            user_messages = req_json.get("messages", [])
            
            # OpenAI API को रिक्वेस्ट भेजना (आप यहाँ अपनी असली की और मॉडल बदल सकते हैं)
            api_key = os.getenv('PRIMARY_API_KEY', 'your-api-key-here')
            req_body = json.dumps({
                "model": "gpt-4o-mini",
                "messages": user_messages
            }).encode('utf-8')
            
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions",
                data=req_body,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )
            
            with urllib.request.urlopen(req) as response:
                res_data = response.read()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(res_data)
                
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            error_response = json.dumps({"error": str(e)}).encode('utf-8')
            self.wfile.write(error_response)

def run():
    server_address = ('0.0.0.0', 3000)
    httpd = HTTPServer(server_address, SimpleProxy)
    print("गेटवे पोर्ट 3000 पर शुरू हो गया है...")
    httpd.serve_forever()

if __name__ == '__main__':
    run()
