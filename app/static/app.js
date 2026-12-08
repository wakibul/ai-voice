const $ = (id) => document.getElementById(id);
async function api(path, options={}) {
  const response = await fetch(path, {headers:{"Content-Type":"application/json"}, ...options});
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || "Request failed");
  return data;
}
function toast(message){$("toast").textContent=message;$("toast").style.display="block";setTimeout(()=>$("toast").style.display="none",2800)}
function money(value){return value == null ? "Not set" : "$"+Number(value).toLocaleString("en-US")}
async function loadAll(){
  try{
    const [leads,calls]=await Promise.all([api("/api/leads"),api("/api/calls")]);
    $("lead-count").textContent=leads.length;$("call-count").textContent=calls.length;
    $("lead-rows").innerHTML=leads.map(l=>`<tr><td><b>${escapeHtml(l.name)}</b><br><small>${escapeHtml(l.lead_id)}</small></td><td>${escapeHtml(l.property_interest)}</td><td>${money(l.budget)}</td><td><span class="pill">${escapeHtml(l.status)}</span></td><td><button class="action" onclick="simulateCall('${encodeURIComponent(l.lead_id)}')">Simulate call</button></td></tr>`).join("") || '<tr><td colspan="5">No leads yet.</td></tr>';
    $("call-rows").innerHTML=calls.slice(0,10).map(c=>`<tr><td><b>${escapeHtml(c.customer_name)}</b></td><td>${escapeHtml(c.lead_id)}</td><td><span class="pill">${escapeHtml(c.status)}</span></td><td>${new Date(c.created_at).toLocaleString()}</td></tr>`).join("") || '<tr><td colspan="4">No call records yet. Simulate a call from the lead table.</td></tr>';
  }catch(e){toast(e.message)}
}
function escapeHtml(s){return String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
async function simulateCall(id){
  try{await api("/api/calls/start",{method:"POST",body:JSON.stringify({lead_id:decodeURIComponent(id)})});toast("Simulated call record created");loadAll()}catch(e){toast(e.message)}
}
function showLeadForm(){$("lead-form").classList.remove("hidden")}
function hideLeadForm(){$("lead-form").classList.add("hidden")}
async function createLead(){
  try{
    await api("/api/leads",{method:"POST",body:JSON.stringify({
      lead_id:$("new-id").value.trim(),name:$("new-name").value.trim(),
      phone:$("new-phone").value.trim(),property_interest:$("new-interest").value.trim(),
      budget:$("new-budget").value ? Number($("new-budget").value) : null
    })});
    hideLeadForm();toast("Lead added");loadAll();
  }catch(e){toast(e.message)}
}
loadAll();
