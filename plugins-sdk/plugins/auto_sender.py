# Auto Sender — desktop port of the AyuGram auto_sender plugin.
# Commands (send as a normal message to the chat you want to feed):
#   .auto N text   — every N seconds send "text" to this chat (N >= 10)
#   .autostop      — stop the loop

import threading
import time

import tdesktop

__id__ = "auto_sender"
__name__ = "Auto Sender"
__version__ = "1.0.0-desktop"
__author__ = "Your Name"

_stop = threading.Event()
_thread = None


def on_load():
    tdesktop.log("Auto Sender ready: .auto N text | .autostop")


def on_unload():
    _stop.set()
    tdesktop.log("Auto Sender unloaded")


def _run(peer_id, interval, text):
    while not _stop.wait(interval):
        if not tdesktop.send_message(peer_id, text):
            tdesktop.log("Auto Sender: send failed, peer not ready")
    tdesktop.log("Auto Sender stopped")


def _start(peer_id, interval, text):
    global _thread
    _stop.clear()
    _thread = threading.Thread(
        target=_run,
        args=(peer_id, interval, text),
        daemon=True,
    )
    _thread.start()
    tdesktop.log("Auto Sender started: every %d s" % interval)


def on_message(message):
    global _thread
    text = (message.get("text") or "").strip()
    peer = message.get("peer_id")
    if not peer or not text.lower().startswith(".auto"):
        return
    if text.lower() == ".autostop":
        _stop.set()
        tdesktop.log("Auto Sender stop requested")
        return
    parts = text.split(None, 2)
    if len(parts) < 3:
        tdesktop.log("Auto Sender usage: .auto N text")
        return
    try:
        interval = int(parts[1])
    except ValueError:
        tdesktop.log("Auto Sender: N must be a number")
        return
    if interval < 10:
        interval = 10
    if _thread and _thread.is_alive():
        _stop.set()
        time.sleep(0.1)
    _start(peer, interval, parts[2])
