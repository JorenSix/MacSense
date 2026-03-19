# iBeer — task runner

# HTML demos (opens in default browser)
perspective:
    open demos/perspective-demo/index.html

paralax:
    open demos/paralax-demo/index.html

synth:
    open demos/synth-demo/index.html

beer:
    open demos/beer-demo/index.html

sound:
    open demos/sound-demo/demo.html

# Serve all demos over HTTP (background daemon, for features requiring secure context)
serve port="8000":
    cd apple-silicon-sensor-to-midi && nohup uv run python -m http.server {{port}} -d ../demos > /dev/null 2>&1 & echo $! > ../.serve.pid
    @echo "Server started on http://localhost:{{port}} (PID $(cat .serve.pid))"

# Stop the background HTTP server
unserve:
    @if [ -f .serve.pid ]; then kill $(cat .serve.pid) 2>/dev/null && rm .serve.pid && echo "Server stopped"; else echo "No server running"; fi

# Python sensor apps (require sudo)
midi:
    cd apple-silicon-sensor-to-midi && sudo uv run main.py midi

mouse:
    cd apple-silicon-sensor-to-hid && sudo uv run main.py mouse

bend:
    cd apple-silicon-sensor-to-midi && sudo uv run main.py bend
