// Netlify Function: receives the order form and forwards it to a Telegram bot.
// Env vars (Netlify → Site settings → Environment variables):
//   TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

const esc = (s) =>
  String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

const clip = (s, n) => String(s ?? "").trim().slice(0, n);

const json = (statusCode, body) => ({
  statusCode,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

exports.handler = async (event) => {
  if (event.httpMethod !== "POST") return json(405, { ok: false });

  const token = process.env.TELEGRAM_BOT_TOKEN;
  const chatId = process.env.TELEGRAM_CHAT_ID;
  if (!token || !chatId) return json(500, { ok: false, error: "not configured" });

  let d;
  try {
    d = JSON.parse(event.body || "{}");
  } catch {
    return json(400, { ok: false });
  }

  // Honeypot: bots fill this field. Pretend success, send nothing.
  if (d["bot-field"]) return json(200, { ok: true });

  const name = clip(d.name, 80);
  const description = clip(d.description, 3000);
  const telegram = clip(d.telegram, 80);
  const phone = clip(d.phone, 30);

  if (!name || description.length < 20 || (!telegram && !phone) || d.agreed !== "yes") {
    return json(400, { ok: false, error: "invalid" });
  }

  const tgLink = telegram
    ? `<a href="https://t.me/${esc(telegram.replace(/^@/, ""))}">${esc(telegram)}</a>`
    : "—";

  const text = [
    "🆕 <b>New project order</b>",
    "",
    `👤 <b>Name:</b> ${esc(name)}`,
    `✈️ <b>Telegram:</b> ${tgLink}`,
    `📞 <b>Phone:</b> ${esc(phone) || "—"}`,
    `🧩 <b>Type:</b> ${esc(clip(d.project_type, 100)) || "—"}`,
    `📅 <b>Deadline:</b> ${esc(clip(d.deadline, 40)) || "—"}`,
    `💰 <b>Budget:</b> ${esc(clip(d.budget, 80)) || "—"}`,
    "",
    `📝 <b>Description:</b>\n${esc(description)}`,
  ].join("\n");

  try {
    const r = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        chat_id: chatId,
        text,
        parse_mode: "HTML",
        disable_web_page_preview: true,
      }),
    });
    if (!r.ok) return json(502, { ok: false });
    return json(200, { ok: true });
  } catch {
    return json(502, { ok: false });
  }
};
