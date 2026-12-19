#!/usr/bin/env node
/**
 * Exhaustive regression gate for uplift website snippets, Playground presets,
 * README/example `.up` snippets, and built website asset integrity.
 *
 * Usage:
 *   node scripts/verify-website-snippets.mjs
 *
 * Requires `website/.ssr` and `website/dist` (run `cd website && npm run build` first)
 * and `up` on PATH.
 */

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { verifyHtmlEntities } from "../website/scripts/verify-html-entities.mjs";

const rootDir = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const websiteDir = path.join(rootDir, "website");
const ssrDir = path.join(websiteDir, ".ssr");
const distDir = path.join(websiteDir, "dist");
const skipUpCheck = process.argv.includes("--skip-up-check");

function fail(msg) {
  console.error(`[FAIL] ${msg}`);
  process.exitCode = 1;
}

function checkUpSnippet(id, code) {
  // Map external package import prefix `from uplift.` to local repo `src/` root `from `
  const localCode = code.replace(/from\s+uplift\./g, "from ");
  const tmpFile = path.join(rootDir, ".tmp_verify_snippet.up");
  fs.writeFileSync(tmpFile, localCode, "utf8");
  try {
    execFileSync("up", ["check", tmpFile], {
      cwd: rootDir,
      encoding: "utf8",
      stdio: ["ignore", "pipe", "pipe"],
    });
    return { id, ok: true };
  } catch (err) {
    const output = `${err.stdout || ""}\n${err.stderr || ""}`.trim();
    return {
      id,
      ok: false,
      error: output.split("\n").slice(0, 8).join("\n"),
    };
  } finally {
    try {
      fs.unlinkSync(tmpFile);
    } catch {}
  }
}

function extractBacktickCodeBlocks(filePath, regex) {
  const src = fs.readFileSync(filePath, "utf8");
  const blocks = [];
  let m;
  let idx = 0;
  while ((m = regex.exec(src)) !== null) {
    idx += 1;
    const raw = m[1].replace(/\\"/g, '"').replace(/\\n/g, "\n");
    blocks.push({ id: `${path.relative(rootDir, filePath)}#${idx}`, code: raw });
  }
  return blocks;
}

function walkFiles(dir, ext) {
  const out = [];
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      out.push(...walkFiles(full, ext));
    } else if (entry.name.endsWith(ext)) {
      out.push(full);
    }
  }
  return out;
}

async function main() {
  if (!fs.existsSync(ssrDir) || !fs.existsSync(distDir)) {
    throw new Error("Missing website/.ssr or website/dist. Run `cd website && npm run build` first.");
  }

  const simMod = await import(pathToFileURL(path.join(ssrDir, "data/simulator.js")).href);
  const docsMod = await import(pathToFileURL(path.join(ssrDir, "data/docs.js")).href);
  const refMod = await import(pathToFileURL(path.join(ssrDir, "data/reference.js")).href);
  const pipeMod = await import(pathToFileURL(path.join(ssrDir, "lib/pipelineSim.js")).href);

  // 1. Verify all `.up` snippets compile/typecheck cleanly via `up check`
  const snippets = [];

  for (const preset of simMod.SIM_PRESETS) {
    snippets.push({ id: `SIM:${preset.id}`, code: preset.sourceCode });
  }
  for (const ch of docsMod.DOC_CHAPTERS) {
    for (const sec of ch.sections) {
      if (sec.code && (!sec.codeLang || sec.codeLang === "up")) {
        snippets.push({ id: `DOC:${ch.slug}#${sec.id}`, code: sec.code });
      }
    }
  }
  for (const mod of refMod.UPLIFT_REF_MODULES) {
    for (const sym of mod.symbols) {
      if (sym.example) {
        snippets.push({ id: `REF:${mod.slug}#${sym.name}`, code: sym.example });
      }
    }
  }

  // InstallPage FIRST_APP
  snippets.push(
    ...extractBacktickCodeBlocks(
      path.join(websiteDir, "src/pages/InstallPage.upx"),
      /const FIRST_APP = `([\s\S]*?)`/g
    )
  );
  // HomePage & UpliftScrollShowcase `.up` blocks
  snippets.push(
    ...extractBacktickCodeBlocks(
      path.join(websiteDir, "src/pages/HomePage.upx"),
      /code:\s*`([\s\S]*?)`/g
    )
  );
  snippets.push(
    ...extractBacktickCodeBlocks(
      path.join(websiteDir, "src/components/UpliftScrollShowcase.upx"),
      /code:\s*`([\s\S]*?)`/g
    )
  );
  // README.md `.up` fenced blocks
  const readmeSrc = fs.readFileSync(path.join(rootDir, "README.md"), "utf8");
  let rmIdx = 0;
  for (const m of readmeSrc.matchAll(/```up\n([\s\S]*?)```/g)) {
    rmIdx += 1;
    snippets.push({ id: `README.md#${rmIdx}`, code: m[1] });
  }

  let passed = 0;
  let failed = 0;
  if (skipUpCheck) {
    console.log(`[verify] up check skipped (--skip-up-check); ${snippets.length} snippets cataloged`);
  } else {
    for (const s of snippets) {
      const res = checkUpSnippet(s.id, s.code);
      if (res.ok) {
        passed += 1;
      } else {
        failed += 1;
        fail(`Snippet ${res.id} failed up check:\n${res.error}`);
      }
    }
    console.log(`[verify] up check snippets: ${passed}/${snippets.length} passed`);

    // Also verify every examples/*.up file passes `up check`
    const exampleFiles = fs
      .readdirSync(path.join(rootDir, "examples"))
      .filter((f) => f.endsWith(".up"))
      .sort();
    let exPassed = 0;
    for (const f of exampleFiles) {
      const full = path.join(rootDir, "examples", f);
      try {
        execFileSync("up", ["check", full], {
          cwd: rootDir,
          encoding: "utf8",
          stdio: ["ignore", "pipe", "pipe"],
        });
        exPassed += 1;
      } catch (err) {
        fail(`Example examples/${f} failed up check: ${(err.stderr || err.stdout || "").trim()}`);
      }
    }
    console.log(`[verify] examples/*.up: ${exPassed}/${exampleFiles.length} passed`);
  }

  // 2. Verify all Playground presets, simPreset references, and Docs Standard v2 integrity
  const presetIds = new Set(simMod.SIM_PRESETS.map((p) => p.id));
  const chapterSlugs = new Set(docsMod.DOC_CHAPTERS.map((c) => c.slug));
  let inlineSimCount = 0;
  let httpExampleCount = 0;
  let visualCount = 0;
  for (const ch of docsMod.DOC_CHAPTERS) {
    if (!ch.mentalModel || !Array.isArray(ch.mentalModel.stages) || ch.mentalModel.stages.length === 0) {
      fail(`DOC:${ch.slug} missing mentalModel`);
    }
    if (!ch.comparison || !Array.isArray(ch.comparison.rows) || ch.comparison.rows.length === 0) {
      fail(`DOC:${ch.slug} missing framework comparison`);
    }
    if (!Array.isArray(ch.pitfalls) || ch.pitfalls.length === 0) {
      fail(`DOC:${ch.slug} missing production pitfalls`);
    }
    if (!Array.isArray(ch.related) || ch.related.length < 2 || ch.related.length > 4) {
      fail(`DOC:${ch.slug} must have 2-4 related docs (got ${ch.related ? ch.related.length : 0})`);
    } else {
      for (const rel of ch.related) {
        if (!chapterSlugs.has(rel)) {
          fail(`DOC:${ch.slug} references unknown related chapter '${rel}'`);
        }
      }
    }
    for (const sec of ch.sections) {
      if (sec.simPreset && !presetIds.has(sec.simPreset)) {
        fail(`DOC:${ch.slug}#${sec.id} references unknown simPreset '${sec.simPreset}'`);
      }
      if (sec.widget === "inline-sim") inlineSimCount += 1;
      if (sec.httpExample) httpExampleCount += 1;
      if (sec.figure || sec.widget === "diagram" || sec.widget === "cast" || sec.widget === "openapi-preview") {
        visualCount += 1;
      }
    }
  }
  console.log(
    `[verify] Docs Standard v2: ${docsMod.DOC_CHAPTERS.length} chapters, ${inlineSimCount} inline live sims, ${httpExampleCount} HTTP request/response outputs, ${visualCount} visual figures/diagrams/casts`
  );
  for (const mod of refMod.UPLIFT_REF_MODULES) {
    for (const sym of mod.symbols) {
      if (sym.simPreset && !presetIds.has(sym.simPreset)) {
        fail(`REF:${mod.slug}#${sym.name} references unknown simPreset '${sym.simPreset}'`);
      }
    }
  }

  let simRuns = 0;
  for (const preset of simMod.SIM_PRESETS) {
    for (const authMode of ["valid", "missing", "expired"]) {
      for (const rateLimitExceeded of [false, true]) {
        const res = pipeMod.runPipelineSimulation({
          ...preset,
          authMode,
          rateLimitExceeded,
        });
        simRuns += 1;
        if (!res || typeof res.statusCode !== "number" || !Array.isArray(res.steps) || res.steps.length === 0) {
          fail(`Playground simulation returned invalid shape for ${preset.id} (${authMode}, rl=${rateLimitExceeded})`);
        }
        try {
          JSON.parse(res.bodyJson);
        } catch (err) {
          fail(`Playground simulation returned invalid JSON body for ${preset.id} (${authMode}): ${err.message}`);
        }
      }
    }
  }
  console.log(`[verify] Playground pipeline simulations: ${simRuns} matrix runs passed`);

  // 3. Verify built CSS has zero unresolved @import directives
  const cssFiles = walkFiles(distDir, ".css");
  if (cssFiles.length === 0) {
    fail("No built CSS files found in website/dist/");
  }
  for (const cssFile of cssFiles) {
    const css = fs.readFileSync(cssFile, "utf8");
    const imports = [...css.matchAll(/@import\s+[^;]+;/g)];
    if (imports.length > 0) {
      fail(`Unresolved @import in ${path.relative(rootDir, cssFile)}: ${imports.map((m) => m[0]).join(", ")}`);
    }
  }
  console.log(`[verify] Built CSS @import check: ${cssFiles.length} file(s) clean`);

  // 4. Verify all built HTML files reference existing local assets
  const htmlFiles = walkFiles(distDir, ".html");
  if (htmlFiles.length === 0) {
    fail("No built HTML files found in website/dist/");
  }
  let checkedAssets = 0;
  for (const htmlFile of htmlFiles) {
    const html = fs.readFileSync(htmlFile, "utf8");
    for (const m of html.matchAll(/(?:href|src)="(\/(?:assets\/[^"]+|docs-assets\/[^"]+|favicon[^"]*|apple-touch-icon\.png[^"]*|og-image\.png[^"]*))"/g)) {
      const rel = m[1].split(/[?#]/)[0].replace(/^\/+/, "");
      const target = path.join(distDir, rel);
      checkedAssets += 1;
      if (!fs.existsSync(target)) {
        fail(`Missing built asset ${m[1]} referenced by ${path.relative(rootDir, htmlFile)}`);
      }
    }
  }
  console.log(`[verify] Built HTML asset references: ${checkedAssets} refs across ${htmlFiles.length} pages clean`);

  // 5. Verify zero literal or double-escaped HTML entities across .upx, JS bundles, and built HTML
  const entityAudit = verifyHtmlEntities({ requireDist: true });
  if (!entityAudit.ok) {
    for (const err of entityAudit.errors.slice(0, 20)) {
      fail(`HTML entity guard: ${err}`);
    }
  } else {
    console.log(
      `[verify] HTML entity guard: 0 violations across ${entityAudit.counts.upx} .upx, ${entityAudit.counts.js} JS, and ${entityAudit.counts.html} HTML file(s)`
    );
  }

  if (process.exitCode && process.exitCode !== 0) {
    process.exit(process.exitCode);
  }
  console.log("[verify] ALL CHECKS PASSED.");
}

main().catch((err) => {
  console.error("[verify] fatal:", err);
  process.exit(1);
});
