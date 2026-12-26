#!/usr/bin/env node
/**
 * agent-docs-check — Zero-dependency deterministic HTTP agent-readability audit.
 * Part of emirflux/coding-agent-sdk-bench (MIT).
 *
 * Checks:
 *  1. Root/docs HTTP status & WAF 403/5xx challenge
 *  2. Accept: text/markdown content negotiation vs text/html byte delta
 *  3. /llms.txt discovery + sampled link integrity (HTTP 405 POST-only endpoints excluded with 0 penalty)
 *  4. Raw no-JS visible word count (JS-shell detection)
 *
 * Usage:
 *   npx agent-docs-check https://docs.example.com
 *   npx agent-docs-check https://docs.example.com --json
 *   npx agent-docs-check docs.example.com --sample 12 --timeout 10000
 */

const UA = "OrnitoDocsCheck/0.1 (+https://github.com/emirflux/coding-agent-sdk-bench)";
const LINK_RE = /\]\((https?:\/\/[^\s)]+)\)/g;

function parseArgs(argv) {
  const args = argv.slice(2);
  let target = "";
  let json = false;
  let sample = 10;
  let timeoutMs = 10000;
  let help = false;

  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--json") json = true;
    else if (a === "-h" || a === "--help") help = true;
    else if (a === "--sample" && args[i + 1]) sample = Math.max(1, Math.min(30, Number(args[++i]) || 10));
    else if (a === "--timeout" && args[i + 1]) timeoutMs = Math.max(2000, Math.min(30000, Number(args[++i]) || 10000));
    else if (!a.startsWith("-") && !target) target = a;
  }

  return { target, json, sample, timeoutMs, help };
}

function normalizeUrl(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  const withProto = /^https?:\/\//i.test(s) ? s : `https://${s}`;
  return new URL(withProto).toString().replace(/\/+$/, "");
}

function stripHtmlWords(html) {
  const cleaned = html
    .replace(/<script[\s\S]*?<\/script>/gi, " ")
    .replace(/<style[\s\S]*?<\/style>/gi, " ")
    .replace(/<noscript[\s\S]*?<\/noscript>/gi, " ")
    .replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  return cleaned ? cleaned.split(" ").length : 0;
}

async function fetchWithTimeout(url, headers, timeoutMs, method = "GET") {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  const start = performance.now();
  try {
    const res = await fetch(url, {
      method,
      headers: { "User-Agent": UA, ...headers },
      redirect: "follow",
      signal: controller.signal,
    });
    const text = method === "HEAD" ? "" : await res.text();
    return {
      ok: true,
      url: res.url,
      status: res.status,
      contentType: res.headers.get("content-type") || "",
      bytes: Buffer.byteLength(text, "utf8"),
      text,
      ms: Math.round(performance.now() - start),
    };
  } catch (err) {
    return {
      ok: false,
      url,
      status: 0,
      contentType: "",
      bytes: 0,
      text: "",
      ms: Math.round(performance.now() - start),
      error: err?.name === "AbortError" ? "TIMEOUT" : String(err?.message || err),
    };
  } finally {
    clearTimeout(timer);
  }
}

async function probeLink(url, timeoutMs) {
  // Prefer GET with short timeout for accurate 404/405/5xx detection across CDNs
  const res = await fetchWithTimeout(url, { Accept: "*/*" }, timeoutMs, "GET");
  return { url, status: res.status, error: res.error || null };
}

async function audit(targetUrl, sampleLimit, timeoutMs) {
  const origin = new URL(targetUrl).origin;
  const testedAt = new Date().toISOString();

  // 1. HTML fetch & Accept: text/markdown negotiation
  const [htmlRes, mdRes] = await Promise.all([
    fetchWithTimeout(targetUrl, { Accept: "text/html,application/xhtml+xml" }, timeoutMs),
    fetchWithTimeout(targetUrl, { Accept: "text/markdown, text/plain;q=0.8, text/html;q=0.5" }, timeoutMs),
  ]);

  const noJsWords = htmlRes.ok && htmlRes.status >= 200 && htmlRes.status < 400 ? stripHtmlWords(htmlRes.text) : 0;
  const wafBlocked = htmlRes.status === 403 || htmlRes.status === 429 || /cf-mitigated|just a moment/i.test(htmlRes.text.slice(0, 4000));
  const servesMarkdown =
    mdRes.ok &&
    mdRes.status >= 200 &&
    mdRes.status < 300 &&
    (/text\/markdown/i.test(mdRes.contentType) || (/text\/plain/i.test(mdRes.contentType) && !/^<!doctype html|^<html/i.test(mdRes.text.trim())));

  // 2. Discover /llms.txt (target path first, then origin root)
  const llmsCandidates = [];
  if (targetUrl !== origin) llmsCandidates.push(`${targetUrl}/llms.txt`);
  llmsCandidates.push(`${origin}/llms.txt`);

  let llmsUrl = null;
  let llmsRes = null;
  for (const cand of llmsCandidates) {
    const r = await fetchWithTimeout(cand, { Accept: "text/plain, text/markdown, */*" }, timeoutMs);
    const looksLikeText =
      r.ok &&
      r.status === 200 &&
      r.bytes > 20 &&
      !/text\/html/i.test(r.contentType) &&
      !/^<!doctype html|^<html/i.test(r.text.trim().slice(0, 200));
    if (looksLikeText) {
      llmsUrl = cand;
      llmsRes = r;
      break;
    }
  }

  // 3. Sample /llms.txt markdown links (HTTP 405 POST-only excluded with 0 penalty)
  const brokenLinks = [];
  const excluded405 = [];
  let sampledCount = 0;

  if (llmsRes) {
    const found = new Set();
    let m;
    while ((m = LINK_RE.exec(llmsRes.text)) !== null) {
      const clean = m[1].replace(/[.,;]+$/, "");
      found.add(clean);
    }
    const sampleUrls = Array.from(found).slice(0, sampleLimit);
    sampledCount = sampleUrls.length;
    const results = await Promise.all(sampleUrls.map((u) => probeLink(u, timeoutMs)));
    for (const r of results) {
      if (r.status === 405) excluded405.push(r);
      else if (r.status === 0 || r.status >= 400) brokenLinks.push(r);
    }
  }

  // 4. Deterministic 0-100 score
  let score = 0;
  const checks = [];

  if (htmlRes.ok && htmlRes.status >= 200 && htmlRes.status < 300 && !wafBlocked) {
    score += 20;
    checks.push({ id: "http_access", pass: true, detail: `HTTP ${htmlRes.status} (${htmlRes.ms} ms)` });
  } else {
    checks.push({ id: "http_access", pass: false, detail: wafBlocked ? `WAF/Challenge HTTP ${htmlRes.status}` : `HTTP ${htmlRes.status || htmlRes.error}` });
  }

  if (noJsWords >= 50) {
    score += 20;
    checks.push({ id: "no_js_density", pass: true, detail: `${noJsWords} visible words in raw HTML` });
  } else if (noJsWords >= 15) {
    score += 10;
    checks.push({ id: "no_js_density", pass: false, detail: `Thin raw HTML (${noJsWords} words)` });
  } else {
    checks.push({ id: "no_js_density", pass: false, detail: `JS-shell risk (${noJsWords} visible words)` });
  }

  if (servesMarkdown) {
    score += 25;
    const savedPct = htmlRes.bytes > 0 ? Math.round((1 - mdRes.bytes / htmlRes.bytes) * 100) : 0;
    checks.push({ id: "accept_markdown", pass: true, detail: `${mdRes.contentType.split(";")[0]} (${mdRes.bytes} B vs ${htmlRes.bytes} B HTML, ${savedPct}% delta)` });
  } else {
    checks.push({ id: "accept_markdown", pass: false, detail: `Missing Accept: text/markdown (returned ${mdRes.contentType.split(";")[0] || mdRes.status})` });
  }

  if (llmsRes) {
    score += 20;
    checks.push({ id: "llms_txt", pass: true, detail: `${llmsUrl} (${llmsRes.bytes} B)` });
  } else {
    checks.push({ id: "llms_txt", pass: false, detail: `Not found at ${llmsCandidates.join(" or ")}` });
  }

  if (llmsRes && brokenLinks.length === 0) {
    score += 15;
    checks.push({ id: "llms_links", pass: true, detail: `${sampledCount} sampled OK (${excluded405.length} HTTP 405 excluded)` });
  } else if (llmsRes) {
    const partial = Math.max(0, 15 - brokenLinks.length * 5);
    score += partial;
    checks.push({ id: "llms_links", pass: false, detail: `${brokenLinks.length}/${sampledCount} broken (${excluded405.length} HTTP 405 excluded)` });
  } else {
    checks.push({ id: "llms_links", pass: false, detail: "Skipped (no /llms.txt)" });
  }

  return {
    targetUrl,
    testedAt,
    userAgent: UA,
    score,
    grade: score >= 95 ? "A+" : score >= 85 ? "A" : score >= 70 ? "B" : score >= 50 ? "C" : "D",
    wafBlocked,
    httpStatus: htmlRes.status,
    htmlBytes: htmlRes.bytes,
    noJsWords,
    servesMarkdown,
    markdownBytes: servesMarkdown ? mdRes.bytes : null,
    markdownContentType: mdRes.contentType || null,
    llmsUrl,
    llmsBytes: llmsRes ? llmsRes.bytes : null,
    sampledLinks: sampledCount,
    brokenLinks,
    excluded405Count: excluded405.length,
    checks,
  };
}

async function main() {
  const opts = parseArgs(process.argv);
  if (opts.help || !opts.target) {
    console.log(`agent-docs-check — Deterministic HTTP agent-readability audit

Usage:
  npx agent-docs-check <url> [--json] [--sample 10] [--timeout 10000]

Examples:
  npx agent-docs-check https://docs.stripe.com
  npx agent-docs-check https://supabase.com/docs --json

Benchmark & Full CI Gate:
  https://github.com/emirflux/coding-agent-sdk-bench
  https://ornitorank.me/tools/agent-docs-qa`);
    process.exit(opts.help ? 0 : 1);
  }

  let normalized;
  try {
    normalized = normalizeUrl(opts.target);
  } catch {
    console.error(`Invalid URL: ${opts.target}`);
    process.exit(1);
  }

  const report = await audit(normalized, opts.sample, opts.timeoutMs);

  if (opts.json) {
    console.log(JSON.stringify(report, null, 2));
    return;
  }

  console.log(`\nagent-docs-check  |  ${report.targetUrl}`);
  console.log(`Score: ${report.score}/100 (${report.grade})  |  Tested: ${report.testedAt}\n`);
  for (const c of report.checks) {
    const icon = c.pass ? "[PASS]" : "[MISS]";
    console.log(`  ${icon} ${c.id.padEnd(16)} ${c.detail}`);
  }
  if (report.brokenLinks.length > 0) {
    console.log("\nBroken /llms.txt links:");
    for (const b of report.brokenLinks) {
      console.log(`  - HTTP ${b.status || b.error}  ${b.url}`);
    }
  }
  console.log(`\nCompare vs 50 top SDK docs: https://ornitorank.me/sdk`);
  console.log(`Full web audit & CI badge:  https://ornitorank.me/tools/agent-docs-qa\n`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
