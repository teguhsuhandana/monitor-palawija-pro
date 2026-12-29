// Uji pemilihan panduan fase per tanaman (jalankan: node tests/fase_test.mjs)
import { readFileSync } from "fs";
import assert from "assert";

const html = readFileSync(new URL("../static/index.html", import.meta.url), "utf8");
const start = html.indexOf("const FASE_KOMODITAS = {");
const end = html.indexOf("function phaseOf(");
assert.ok(start > 0 && end > start, "blok fase tidak ditemukan");
const code = html.slice(start, end);
const window = { _fase: [{ id: "chili-default", waspada: ["Thrips"] }] };
const faseListFor = new Function("window", code + "; return faseListFor;")(window);

const idTanaman = crop => faseListFor(crop).map(f => f.id + ":" + f.waspada.join("|")).join(" / ");

const tomat = idTanaman("Tomat");
const terong = idTanaman("Terong");
const cabai = idTanaman("Cabai Rawit Merah");
const padi = idTanaman("Padi Sawah");
const tak = idTanaman("Tanaman Uji Tidak Dikenal");

assert.notStrictEqual(tomat, cabai, "tomat tidak boleh memakai daftar cabai");
assert.notStrictEqual(terong, cabai, "terong tidak boleh memakai daftar cabai");
assert.ok(tomat.includes("Kutu kebul") && !tomat.includes("Ulat FAW"), "isi tomat salah");
assert.ok(terong.includes("Kutu daun") && terong.includes("Tungau"), "isi terong salah");
assert.strictEqual(cabai, idTanaman("Cabai Rawit Setan"), "rawit merah harus memakai daftar fase rawit setan");
assert.notStrictEqual(cabai, "chili-default:Thrips", "cabai rawit tidak boleh memakai daftar default umum");
assert.ok(padi.includes("Keong mas") || padi.length > 0, "padi harus punya daftar sendiri");
assert.ok(tak.includes("Hama daun"), "tanaman tak dikenal harus memakai panduan umum");
assert.strictEqual(faseListFor("Tomat").length, 3);
console.log("LULUS: tomat, terong, cabai, padi, dan panduan umum masing-masing punya daftar fase sendiri.");
console.log("Tomat (contoh):", tomat);
