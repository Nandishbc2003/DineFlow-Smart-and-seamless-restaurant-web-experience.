"""Server-Sent Events hub: real-time push to every connected browser."""
import json, queue, threading, time

class EventHub:
    def __init__(self):
        self._subs = []
        self._lock = threading.Lock()
        self.history = []

    def subscribe(self):
        q = queue.Queue(maxsize=200)
        with self._lock:
            self._subs.append(q)
        return q

    def unsubscribe(self, q):
        with self._lock:
            if q in self._subs:
                self._subs.remove(q)

    def publish(self, event: str, data: dict):
        payload = {"event": event, "data": data, "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        self.history = (self.history + [payload])[-100:]
        with self._lock:
            subs = list(self._subs)
        for q in subs:
            try:
                q.put_nowait(payload)
            except queue.Full:
                pass
        return payload

    @property
    def online(self):
        with self._lock:
            return len(self._subs)

    @staticmethod
    def format(payload: dict) -> bytes:
        return f"event: {payload['event']}\ndata: {json.dumps(payload)}\n\n".encode()

hub = EventHub()
