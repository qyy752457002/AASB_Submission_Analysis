/**
 * Build EasyR1-style train/test JSON from question_analyses/*_analysis.json
 * Split: 90% train / 10% test (seeded shuffle).
 * Run: node build_easyr1_dataset.mjs
 */

import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

function bulletsToText(items) {
  if (!items || !items.length) return "NONE";
  const parts = items
    .map((x) => (typeof x === "string" ? x.trim() : String(x).trim()))
    .filter(Boolean);
  return parts.length ? parts.join("\n") : "NONE";
}

function loadRecords(analysesDir) {
  const records = [];
  const files = fs
    .readdirSync(analysesDir)
    .filter((n) => /q\d+_analysis\.json$/.test(n));
  files.sort((a, b) => {
    const na = parseInt(a.match(/q(\d+)/)[1], 10);
    const nb = parseInt(b.match(/q(\d+)/)[1], 10);
    return na - nb;
  });
  for (const name of files) {
    const m = name.match(/q(\d+)_analysis\.json$/);
    if (!m) continue;
    const qnum = m[1];
    const data = JSON.parse(fs.readFileSync(path.join(analysesDir, name), "utf8"));
    const qtext = data.question.question.trim();
    const questionField = `[Question ${qnum}] ${qtext}`;
    for (const row of data.classifications) {
      records.push({
        problem: {
          question: questionField,
          organization: row.org_name,
          conditions: bulletsToText(row.conditions),
          key_rationale: bulletsToText(row.key_rationale),
        },
        position: row.position,
      });
    }
  }
  return records;
}

function shuffle(arr, rng) {
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
}

/** Mulberry32 PRNG for reproducible shuffle (seed 42) */
function mulberry32(a) {
  return function () {
    let t = (a += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function writeSplit(outDir, subset) {
  fs.mkdirSync(outDir, { recursive: true });
  const problems = subset.map((r) => r.problem);
  const answers = subset.map((r) => r.position);
  fs.writeFileSync(
    path.join(outDir, "problem.json"),
    JSON.stringify(problems, null, 2) + "\n",
    "utf8"
  );
  fs.writeFileSync(
    path.join(outDir, "answer.json"),
    JSON.stringify(answers, null, 2) + "\n",
    "utf8"
  );
}

const root = __dirname;
const analysesDir = path.join(root, "question_analyses");
const trainDir = path.join(root, "train_set");
const testDir = path.join(root, "test_set");

const records = loadRecords(analysesDir);
const rng = mulberry32(42);
shuffle(records, rng);

const n = records.length;
const nTest = Math.max(1, Math.round(n * 0.1));
const testRecs = records.slice(0, nTest);
const trainRecs = records.slice(nTest);

writeSplit(trainDir, trainRecs);
writeSplit(testDir, testRecs);

console.log(`Total records: ${n}`);
console.log(`train_set: ${trainRecs.length} -> ${trainDir}`);
console.log(`test_set:  ${testRecs.length} -> ${testDir}`);
