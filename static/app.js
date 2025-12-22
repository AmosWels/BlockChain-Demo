async function fetchJSON(url, opts) {
  const res = await fetch(url, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = data?.error ? `${data.error}` : `Request failed: ${res.status}`;
    throw new Error(msg);
  }
  return data;
}

function fmtTime(ts) {
  const d = new Date(ts * 1000);
  return d.toLocaleString();
}

function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  Object.entries(attrs).forEach(([k, v]) => {
    if (k === "class") node.className = v;
    else if (k === "text") node.textContent = v;
    else node.setAttribute(k, v);
  });
  children.forEach((c) => node.appendChild(c));
  return node;
}

function renderChain(container, payload) {
  container.innerHTML = "";
  const chain = payload.chain || [];

  const meta = document.getElementById("chainMeta");
  const verification = payload.verification || {};
  meta.textContent = `Length: ${payload.length} • Valid: ${
    verification.valid ? "YES" : "NO"
  }`;

  chain.forEach((b) => {
    const header = el("div", { class: "blockHeader" }, [
      el("div", { class: "blockTitle", text: `Block #${b.index}` }),
      el("div", { class: "blockTime muted", text: fmtTime(b.timestamp) }),
    ]);

    const recordPretty = JSON.stringify(b.record, null, 2);

    const body = el("div", { class: "blockBody" }, [
      el("div", { class: "kv" }, [
        el("div", { class: "k muted", text: "hash" }),
        el("code", { class: "v", text: b.hash }),
      ]),
      el("div", { class: "kv" }, [
        el("div", { class: "k muted", text: "previous_hash" }),
        el("code", { class: "v", text: b.previous_hash }),
      ]),
      el("div", { class: "kv" }, [
        el("div", {
          class: "k muted",
          title:
            "Nonce: A number changed during mining to find a hash starting with zeros (Proof of Work)",
          text: "nonce",
        }),
        el("code", { class: "v", text: String(b.nonce) }),
      ]),
      el("div", { class: "kv" }, [
        el("div", { class: "k muted", text: "record" }),
        el("pre", { class: "v pre", text: recordPretty }),
      ]),
    ]);

    const block = el("div", { class: "block", id: `block-${b.index}` }, [
      header,
      body,
    ]);
    container.appendChild(block);
  });
}

function setStatus(msg, kind = "info") {
  const s = document.getElementById("status");
  s.className = `status ${kind}`;
  s.textContent = msg;
}

function setSearchStatus(msg, kind = "info") {
  const s = document.getElementById("searchStatus");
  s.classList.remove("hidden");
  s.className = `status ${kind}`;
  s.textContent = msg;
}

function clearSearchStatus() {
  const s = document.getElementById("searchStatus");
  s.classList.add("hidden");
  s.textContent = "";
}

function renderSearchResults(payload) {
  const container = document.getElementById("searchResults");
  container.innerHTML = "";

  const results = payload.results || [];
  if (!results.length) {
    container.appendChild(el("div", { class: "muted", text: "No matches." }));
    return;
  }

  results.forEach((r) => {
    const recordPretty = JSON.stringify(r.record, null, 2);

    const head = el("div", { class: "resultHead" }, [
      el("div", { class: "resultTitle", text: `Block #${r.block_index}` }),
      el("div", { class: "muted", text: fmtTime(r.timestamp) }),
    ]);

    const jump = el("a", {
      class: "link",
      href: `#block-${r.block_index}`,
      text: "Jump to block",
    });

    const card = el("div", { class: "result" }, [
      head,
      el("div", { class: "row" }, [jump]),
      el("pre", { class: "pre", text: recordPretty }),
    ]);

    container.appendChild(card);
  });
}

async function refresh() {
  setStatus("Loading chain…", "info");
  const payload = await fetchJSON("/api/chain");
  renderChain(document.getElementById("chain"), payload);
  setStatus(
    payload.verification?.valid
      ? "Chain is valid ✅"
      : `Chain INVALID: ${payload.verification?.reason}`,
    payload.verification?.valid ? "ok" : "bad"
  );
}

async function verify() {
  const payload = await fetchJSON("/api/verify");
  if (payload.valid) setStatus("Verify: chain is valid ✅", "ok");
  else
    setStatus(
      `Verify failed: ${payload.reason} (block ${payload.bad_block_index})`,
      "bad"
    );
}

function toggleFields() {
  const type = document.getElementById("record_type").value;
  const land = document.getElementById("landFields");
  const generic = document.getElementById("genericFields");
  if (type === "land_title") {
    land.classList.remove("hidden");
    generic.classList.add("hidden");
  } else {
    land.classList.add("hidden");
    generic.classList.remove("hidden");
  }
}

document
  .getElementById("refreshBtn")
  .addEventListener("click", () =>
    refresh().catch((e) => setStatus(e.message, "bad"))
  );
document
  .getElementById("verifyBtn")
  .addEventListener("click", () =>
    verify().catch((e) => setStatus(e.message, "bad"))
  );
document.getElementById("record_type").addEventListener("change", toggleFields);

document.getElementById("recordForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.currentTarget;
  const fd = new FormData(form);
  const payload = Object.fromEntries(fd.entries());

  // Trim strings
  Object.keys(payload).forEach((k) => {
    if (typeof payload[k] === "string") payload[k] = payload[k].trim();
  });

  setStatus("Mining… (Proof of Work)", "info");
  try {
    await fetchJSON("/api/records", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    setStatus("Record added. New block mined ✅", "ok");
    form.reset();
    document.getElementById("record_type").value = "land_title";
    toggleFields();
    await refresh();
  } catch (err) {
    setStatus(err.message || "Failed", "bad");
  }
});

document.getElementById("searchForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const form = e.currentTarget;
  const fd = new FormData(form);

  const params = new URLSearchParams();
  for (const [k, v] of fd.entries()) {
    const s = String(v || "").trim();
    if (s) params.set(k, s);
  }

  setSearchStatus("Searching…", "info");
  try {
    const payload = await fetchJSON(`/api/records/search?${params.toString()}`);
    setSearchStatus(`Found ${payload.count} match(es).`, "ok");
    renderSearchResults(payload);
  } catch (err) {
    setSearchStatus(err.message || "Search failed", "bad");
  }
});

document
  .getElementById("clearSearchBtn")
  .addEventListener("click", async () => {
    const form = document.getElementById("searchForm");
    form.reset();
    renderSearchResults({ results: [] });
    clearSearchStatus();
    await refresh().catch((e) => setStatus(e.message, "bad"));
  });

toggleFields();
refresh().catch((e) => setStatus(e.message, "bad"));
