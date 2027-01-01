/* API client: every screen talks to the real backend in /backend. */
const API = {
  token: localStorage.getItem("cc_token") || "",
  user: JSON.parse(localStorage.getItem("cc_user") || "null"),
  async call(method, path, body) {
    const res = await fetch(path, {
      method,
      headers: {"Content-Type": "application/json",
                ...(this.token ? {Authorization: "Bearer " + this.token} : {})},
      body: body ? JSON.stringify(body) : undefined
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error((data.error && data.error.message) || ("HTTP " + res.status));
    return data;
  },
  get(p){ return this.call("GET", p); },
  post(p,b){ return this.call("POST", p, b); },
  patch(p,b){ return this.call("PATCH", p, b); },
  del(p){ return this.call("DELETE", p); },
  setAuth(token, user){
    this.token = token; this.user = user;
    localStorage.setItem("cc_token", token);
    localStorage.setItem("cc_user", JSON.stringify(user));
  },
  logout(){
    this.token = ""; this.user = null;
    localStorage.removeItem("cc_token"); localStorage.removeItem("cc_user");
  }
};
/* Real-time: Server-Sent Events from GET /api/events */
function connectRealtime(onEvent){
  const src = new EventSource("/api/events");
  const dot = document.getElementById("liveDot");
  src.onopen = () => { dot.textContent = "● LIVE"; dot.classList.remove("off"); };
  src.onerror = () => { dot.textContent = "● RECONNECTING"; dot.classList.add("off"); };
  ["connected","order.created","order.status","payment.paid","reservation.created",
   "reservation.status","review.created","message.created","inventory.low",
   "inventory.updated","menu.updated","settings.updated"].forEach(name => {
    src.addEventListener(name, e => { try { onEvent(name, JSON.parse(e.data).data); } catch(_){} });
  });
  return src;
}
