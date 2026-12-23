#!/bin/bash
set -e

PORT="${PORT:-10000}"

echo ">> STARTING HEALTH SERVER ON PORT ${PORT}..."
python3 - <<'PY' &
import http.server
import os
import socketserver
import threading

port = int(os.environ.get("PORT", "10000"))

class HealthHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        pass

server = socketserver.ThreadingTCPServer(("0.0.0.0", port), HealthHandler)
threading.Thread(target=server.serve_forever, daemon=True).start()
PY

cd /MusicPlayer

echo ">> STARTING MUSIC PLAYER USERBOT..."
cat <<'EOF'
#     #                        
##   ## #    #  ####  #  ####  
# # # # #    # #      # #    # 
#  #  # #    #  ####  # #      
#     # #    #      # # #      
#     # #    # #    # # #    # 
#     #  ####   ####  #  ####  
                               
######                                    
#     # #        ##   #   # ###### #####  
#     # #       #  #   # #  #      #    # 
######  #      #    #   #   #####  #    # 
#       #      ######   #   #      #####  
#       #      #    #   #   #      #   #  
#       ###### #    #   #   ###### #    # 
                                          
MUSIC PLAYER USERBOT IS SUCCESSFULLY DEPLOYED!
EOF

exec python3 main.py
