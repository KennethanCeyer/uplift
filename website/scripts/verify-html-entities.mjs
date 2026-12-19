#!/usr/bin/env node
/**
 * Build-time HTML entity regression guard for uplift website.
 *
 * Verifies:
 *  1. Zero literal or double-escaped HTML entities in website/src/**\/*.upx
 *  2. Zero literal HTML entities in built JS bundles (website/dist/assets/**\/*.js)
 *     and emitted SSR modules (website/.ssr/**\/*.js)
 *  3. Zero double-escaped HTML entities (e.g. &amp;amp;, &amp;lt;, &amp;#39;) or
 *     user-visible literal entities after single HTML decode in built HTML
 *     (website/dist/**\/*.html)
 */

import fs from "node:fs";
import path from "node:path";

const websiteDir = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const srcDir = path.join(websiteDir, "src");
const distDir = path.join(websiteDir, "dist");
const ssrDir = path.join(websiteDir, ".ssr");

const LITERAL_ENTITY_RE =
  /&(?:amp|lt|gt|quot|apos|nbsp|mdash|ndash|hellip|copy|reg|trade|laquo|raquo|bull|middot|times|divide|rarr|larr|#[0-9]{1,6}|#x[0-9a-fA-F]{1,6});/g;
const DOUBLE_ESCAPED_RE =
  /&amp;(?:amp|lt|gt|quot|apos|nbsp|mdash|ndash|hellip|copy|reg|trade|#[0-9]{1,6}|#x[0-9a-fA-F]{1,6});/g;
// Legitimate HTML escaper idioms inside third-party bundled vendor libraries (e.g. @kennethanceyer/termrec-player)
const VENDOR_ESCAPER_LINE_RE =
  /(?:ch\s*===\s*["']&["']|ch\s*===\s*["']<["']|ch\s*===\s*["']>["']|ch\s*===\s*'\"'|ch\s*===\s*"'")\)\s*out\s*\+=\s*["']&(?:amp|lt|gt|quot|#39);["'];/g;

function walk(dir, ext) {
  const out = [];
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      out.push(...walk(full, ext));
    } else if (entry.name.endsWith(ext)) {
      out.push(full);
    }
  }
  return out;
}

function decodeHtmlOnce(html) {
  return html
    .replace(/&quot;/g, '"')
    .replace(/&apos;|&#39;|&#x27;/gi, "'")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&");
}

function snippet(text, index) {
  const start = Math.max(0, index - 30);
  const end = Math.min(text.length, index + 45);
  return text.slice(start, end).replace(/\s+/g, " ");
}

export function verifyHtmlEntities({ requireDist = true } = {}) {
  const errors = [];

  // 1. Source .upx audit
  const upxFiles = walk(srcDir, ".upx");
  for (const file of upxFiles) {
    const rel = path.relative(websiteDir, file);
    const content = fs.readFileSync(file, "utf8");
    for (const m of content.matchAll(LITERAL_ENTITY_RE)) {
      errors.push(`Source entity ${m[0]} in ${rel}: "${snippet(content, m.index)}"`);
    }
  }

  // 2. Built JS bundles + SSR modules audit
  if (requireDist) {
    const jsFiles = [
      ...walk(path.join(distDir, "assets"), ".js"),
      ...walk(ssrDir, ".js"),
    ];
    if (jsFiles.length === 0) {
      errors.push("No built JS bundles found in website/dist/assets/ or website/.ssr/");
    }
    for (const file of jsFiles) {
      const rel = path.relative(websiteDir, file);
      const rawContent = fs.readFileSync(file, "utf8");
      const content = rel.startsWith("dist/assets")
        ? rawContent.replace(VENDOR_ESCAPER_LINE_RE, "")
        : rawContent;
      for (const m of content.matchAll(LITERAL_ENTITY_RE)) {
        errors.push(`Bundled JS entity ${m[0]} in ${rel}: "${snippet(content, m.index)}"`);
      }
    }

    // 3. Built HTML audit (double-escaped & visible literal entities after single decode)
    const htmlFiles = walk(distDir, ".html");
    if (htmlFiles.length === 0) {
      errors.push("No built HTML files found in website/dist/");
    }
    for (const file of htmlFiles) {
      const rel = path.relative(websiteDir, file);
      const html = fs.readFileSync(file, "utf8");

      for (const m of html.matchAll(DOUBLE_ESCAPED_RE)) {
        errors.push(`Double-escaped HTML entity ${m[0]} in ${rel}: "${snippet(html, m.index)}"`);
      }

      // Strip <script> and <style> blocks, decode standard HTML entities once, then check visible text
      const withoutScripts = html
        .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, " ")
        .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, " ");
      const textOnly = withoutScripts.replace(/<[^>]+>/g, " ");
      const decodedText = decodeHtmlOnce(textOnly);
      for (const m of decodedText.matchAll(LITERAL_ENTITY_RE)) {
        errors.push(`Visible literal HTML entity ${m[0]} in ${rel}: "${snippet(decodedText, m.index)}"`);
      }
    }

    return {
      ok: errors.length === 0,
      errors,
      counts: {
        upx: upxFiles.length,
        js: jsFiles.length,
        html: htmlFiles.length,
      },
    };
  }

  return {
    ok: errors.length === 0,
    errors,
    counts: { upx: upxFiles.length, js: 0, html: 0 },
  };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const res = verifyHtmlEntities({ requireDist: true });
  if (!res.ok) {
    console.error(`[verify-html-entities] FAILED with ${res.errors.length} violation(s):`);
    for (const err of res.errors.slice(0, 30)) {
      console.error(`  - ${err}`);
    }
    process.exit(1);
  }
  console.log(
    `[verify-html-entities] PASS: 0 literal/double-escaped entities across ${res.counts.upx} .upx, ${res.counts.js} JS, and ${res.counts.html} HTML file(s).`
  );
}
