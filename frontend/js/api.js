/* API client: every screen talks to the real backend in /backend.
   Audit fix: storage never throws, realtime never kills boot. */
const ccMemory = {};
const ccStore = {
  get(k){ try { return localStorage.getItem(k); } catch(e){ return ccMemory[k] || null; } },
  set(k,v){ ccMemory[k] = String(v); try { localStorage.setItem(k, v); } catch(e){} },
  remove(k){ delete ccMemory[k]; try { localStorage.removeItem(k); } catch(e){} }
};
const API = {
  token: ccStore.get("cc_token") || "",
  user: (() => { try { return JSON.parse(ccStore.get("cc_user") || "null"); } catch(e){ return null; } })(),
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
    ccStore.set("cc_token", token);
    ccStore.set("cc_user", JSON.stringify(user));
  },
  logout(){
    this.token = ""; this.user = null;
    ccStore.remove("cc_token"); ccStore.remove("cc_user");
  }
};
/* Real-time: Server-Sent Events from GET /api/events */
function connectRealtime(onEvent){
  const dot = document.getElementById("liveDot");
  let src = null;
  try { src = new EventSource("/api/events"); }
  catch(e){ if (dot) { dot.textContent = "● OFFLINE"; dot.classList.add("off"); } return {close(){}}; }
  src.onopen = () => { if (dot) { dot.textContent = "● LIVE"; dot.classList.remove("off"); } };
  src.onerror = () => { if (dot) { dot.textContent = "● RECONNECTING"; dot.classList.add("off"); } };
  ["connected","order.created","order.status","payment.paid","reservation.created",
   "reservation.status","review.created","message.created","inventory.low",
   "inventory.updated","menu.updated","settings.updated"].forEach(name => {
    src.addEventListener(name, e => { try { onEvent(name, JSON.parse(e.data).data); } catch(_){} });
  });
  return src;
}
