const $ = id => document.getElementById(id);
const MODEL = "Qwen2.5-1.5B-Instruct-q4f16_1-MLC";
const STORAGE = "kunigpt-local-chat-v1";
const SYSTEM = "You are Kuni, an experimental AI assistant configured as Kuzushi 1, based on Qwen2.5-1.5B-Instruct. Be helpful, honest, age-appropriate and concise. Be clear about uncertainty. Do not claim to have internet access, personal data, or abilities you do not have. Avoid assisting harm, abuse, exploitation or dangerous wrongdoing.";
let engine = null, busy = false, loading = false, messages = [];
try { const saved = JSON.parse(localStorage.getItem(STORAGE) || "[]"); if (Array.isArray(saved)) messages = saved.filter(m => m && ["user","assistant"].includes(m.role) && typeof m.content === "string").slice(-40).map(m => ({role:m.role,content:m.content.slice(0,8000)})); } catch {}
function persist() { try { localStorage.setItem(STORAGE, JSON.stringify(messages.slice(-40))); } catch {} }
function sync() { $("send").disabled = !engine || busy || !$("prompt").value.trim(); $("clear").disabled = busy || loading; $("load").disabled = loading || Boolean(engine); $("prompt").disabled = busy; }
function render() {
  $("chat").replaceChildren();
  for (const m of messages) {
    const node = document.createElement("article"); node.className = "message " + m.role;
    if (m.role === "assistant") { const title = document.createElement("div"); title.className = "speaker"; title.textContent = "kuzushi 1"; node.append(title); }
    const copy = document.createElement("div"); copy.textContent = m.content || "…"; node.append(copy); $("chat").append(node);
  }
  if (engine && messages.length) $("intro").hidden = true; else $("intro").hidden = false;
}
$("load").addEventListener("click", async () => {
  if (loading || engine) return;
  $("error").textContent = "";
  if (!navigator.gpu) { $("load-text").textContent = "this browser does not expose webgpu. try a recent chrome or edge browser on a compatible computer."; return; }
  loading = true; $("state").textContent = "loading model"; $("progress").hidden = false; $("load-text").textContent = "starting model download…"; sync();
  try {
    const adapter = await navigator.gpu.requestAdapter(); if (!adapter) throw new Error("No compatible GPU adapter was found.");
    const { CreateMLCEngine } = await import("https://esm.run/@mlc-ai/web-llm@0.2.89");
    engine = await CreateMLCEngine(MODEL, {initProgressCallback: report => { $("progress").value = Math.max(0, Math.min(1, report.progress || 0)); $("load-text").textContent = "loading… " + Math.round(Math.max(0, Math.min(1, report.progress || 0)) * 100) + "%"; }});
    $("state").textContent = "ready"; $("setup").hidden = true; $("prompt").focus(); render();
  } catch (e) { $("state").textContent = "not loaded"; $("load-text").textContent = "could not load the model. check your connection, available memory and webgpu support; then retry."; console.error(e); }
  finally { loading = false; sync(); }
});
$("clear").addEventListener("click", () => { if(busy || loading) return; messages = []; persist(); $("error").textContent = ""; render(); $("prompt").value = ""; sync(); });
$("prompt").addEventListener("input", sync);
$("prompt").addEventListener("keydown", event => { if(event.key === "Enter" && !event.shiftKey && !event.isComposing){ event.preventDefault(); if(!$("send").disabled) $("composer").requestSubmit(); }});
$("composer").addEventListener("submit", async event => {
  event.preventDefault(); const prompt = $("prompt").value.trim(); if(!engine || busy || !prompt) return;
  busy = true; $("error").textContent = ""; messages.push({role:"user",content:prompt}); $("prompt").value = ""; persist();
  const context = []; let chars = 0;
  for (let i=messages.length-1;i>=0;i--) { const item = messages[i]; if (chars + item.content.length > 5500) break; context.unshift(item); chars += item.content.length; }
  while (context.length && context[0].role === "assistant") context.shift();
  const answer={role:"assistant",content:""}; messages.push(answer); render(); sync();
  try {
    const stream = await engine.chat.completions.create({messages:[{role:"system",content:SYSTEM},...context],stream:true,temperature:0.65,max_tokens:384});
    for await (const chunk of stream) { answer.content += chunk.choices?.[0]?.delta?.content || ""; const body = $("chat").lastElementChild?.lastElementChild; if(body) body.textContent = answer.content || "…"; }
    if(!answer.content.trim()) throw new Error("Empty response");
    persist();
  } catch(e) { if(!answer.content) messages.pop(); else persist(); $("error").textContent = "could not finish the response. try a shorter message or restart the model by reloading the page."; console.error(e); }
  finally { busy=false; render(); sync(); $("prompt").focus(); }
});
render(); sync();