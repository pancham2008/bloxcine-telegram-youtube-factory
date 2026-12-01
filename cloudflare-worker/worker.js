// BloxCine Pro v4.1 — ₹0 24x7 Cloudflare Worker (Telegram story.json -> GitHub Actions Render & YouTube Publish)
// Required Secrets in Cloudflare Worker Settings -> Variables & Secrets:
//   TELEGRAM_BOT_TOKEN  (from @BotFather)
//   ALLOWED_CHAT_ID     (your Telegram numeric chat ID)
//   GH_TOKEN            (GitHub PAT with repo + workflow scope)
//   GH_REPO             (e.g. "pancham2008/bloxcine-youtube-factory")

export default {
  async fetch(request, env) {
    if (request.method !== "POST") {
      return new Response("BloxCine Telegram-to-YouTube Worker is LIVE.", { status: 200 });
    }
    try {
      const update = await request.json();
      const msg = update.message || update.edited_message;
      if (!msg || !msg.chat) return new Response("ok");

      const chatId = String(msg.chat.id);
      if (env.ALLOWED_CHAT_ID && chatId !== String(env.ALLOWED_CHAT_ID)) {
        return new Response("unauthorized", { status: 200 });
      }

      const text = (msg.text || msg.caption || "").trim();
      const privacy = text.toLowerCase().includes("draft") || text.toLowerCase().includes("unlisted")
        ? "unlisted"
        : text.toLowerCase().includes("private") ? "private" : "public";

      // Command: /status
      if (text === "/status") {
        const runs = await ghFetch(env, `/repos/${env.GH_REPO}/actions/runs?per_page=1`);
        const latest = runs.workflow_runs?.[0];
        const statusTxt = latest
          ? `📊 Latest Run: <b>${latest.status}</b> (${latest.conclusion || "running"})\n🔗 ${latest.html_url}`
          : "No runs found yet.";
        await tgReply(env, chatId, statusTxt);
        return new Response("ok");
      }

      // Extract story.json either from uploaded .json document OR pasted JSON text
      let rawJson = null;
      if (msg.document && msg.document.file_name && msg.document.file_name.endsWith(".json")) {
        const fInfo = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/getFile?file_id=${msg.document.file_id}`).then(r => r.json());
        const filePath = fInfo.result?.file_path;
        if (filePath) {
          rawJson = await fetch(`https://api.telegram.org/file/bot${env.TELEGRAM_BOT_TOKEN}/${filePath}`).then(r => r.text());
        }
      } else if (text.startsWith("{") && text.endsWith("}")) {
        rawJson = text;
      }

      if (!rawJson) {
        await tgReply(
          env,
          chatId,
          "🎬 <b>BloxCine Factory Ready!</b>\n\nफक्त <code>story.json</code> फाईल पाठवा (किंवा JSON पेस्ट करा).\n• डायरेक्ट पब्लिशसाठी: फक्त फाईल पाठवा\n• ड्राफ्ट/Unlisted साठी: कॅप्शनमध्ये <code>draft</code> लिहा\n• स्टेटससाठी: <code>/status</code>"
        );
        return new Response("ok");
      }

      // Validate JSON structure before pushing to GitHub
      let parsed;
      try {
        parsed = JSON.parse(rawJson);
        if (!Array.isArray(parsed.shots) || parsed.shots.length === 0) {
          throw new Error("story.json मध्ये 'shots' array नाही!");
        }
      } catch (err) {
        await tgReply(env, chatId, `❌ <b>Invalid story.json:</b> ${err.message}`);
        return new Response("ok");
      }

      // Commit projects/inbox/story.json to GitHub
      const path = "projects/inbox/story.json";
      let sha = undefined;
      try {
        const existing = await ghFetch(env, `/repos/${env.GH_REPO}/contents/${path}`);
        sha = existing.sha;
      } catch (_) {}

      const pretty = JSON.stringify(parsed, null, 2);
      const b64 = btoa(unescape(encodeURIComponent(pretty)));
      await ghFetch(env, `/repos/${env.GH_REPO}/contents/${path}`, "PUT", {
        message: `Telegram inbox: ${parsed.title || "New BloxCine Short"}`,
        content: b64,
        sha,
      });

      // Trigger GitHub Actions workflow_dispatch
      await ghFetch(env, `/repos/${env.GH_REPO}/actions/workflows/render-and-publish.yml/dispatches`, "POST", {
        ref: "main",
        inputs: { privacy },
      });

      await tgReply(
        env,
        chatId,
        `✅ <b>${parsed.title || "story.json"}</b> मिळाली!\n\n🎬 GitHub Actions वर 1080×1920 Full HD 3D रेंडर, Edge-TTS व्हॉईसओव्हर, कॅप्शन्स आणि YouTube पब्लिश (<b>${privacy}</b>) सुरू झालं आहे.\n⏳ ३–५ मिनिटांत फायनल व्हिडिओ आणि YouTube लिंक इथेच येईल!`
      );
      return new Response("ok");
    } catch (e) {
      return new Response("error: " + e.message, { status: 200 });
    }
  },
};

async function ghFetch(env, endpoint, method = "GET", body = null) {
  const res = await fetch(`https://api.github.com${endpoint}`, {
    method,
    headers: {
      Authorization: `Bearer ${env.GH_TOKEN}`,
      Accept: "application/vnd.github+json",
      "User-Agent": "BloxCine-Cloudflare-Worker",
      ...(body ? { "Content-Type": "application/json" } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 204) return {};
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || `GitHub HTTP ${res.status}`);
  return data;
}

async function tgReply(env, chatId, text) {
  await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/sendMessage`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ chat_id: chatId, text, parse_mode: "HTML" }),
  });
}
