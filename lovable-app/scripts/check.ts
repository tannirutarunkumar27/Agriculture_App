// Acceptance check from the Lovable brief: runs the TypeScript engine on the Chennai wet-land field.
import { Advisor, type EngineData } from "../src/lib/engine";
import { PLACES, buildRequest } from "../src/lib/climate";
import { EMPTY_FIELD } from "../src/lib/fields";
import data from "../src/data/engine-data.json";
import { advisorFor, hasStateKnowledge, stateShare } from "../src/lib/state-knowledge";

const advisor = new Advisor(data as unknown as EngineData);
const idx = PLACES.districts.findIndex((d) => d[0] === "Chennai" && PLACES.states[d[1]].normalize("NFD").replace(/[\u0300-\u036f]/g, "") === "Tamil Nadu");
if (idx < 0) throw new Error("Chennai not found");
const field = { ...EMPTY_FIELD, land: "wet" as const, districtIndex: idx, stateIndex: PLACES.districts[idx][1], drainage: "poor" as const, texture: "heavy" as const };
const tiers = (season: "kharif" | "rabi" | "zaid") => {
  const r = advisor.advise(buildRequest(field, season, null));
  const by = (t: string) => r.advice.filter((a) => a.tier === t).map((a) => a.crop);
  return { good: by("good"), marginal: by("marginal"), unfit: by("unfit").length };
};
let failed = 0;
const eq = (label: string, got: unknown, want: unknown) => {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  console.log(ok ? "PASS" : "FAIL", label, ok ? "" : `got ${JSON.stringify(got)} want ${JSON.stringify(want)}`);
  if (!ok) failed++;
};
const k = tiers("kharif");
eq("kharif good = rice only", k.good, ["rice"]);
eq("kharif marginal", [...k.marginal].sort(), ["jute", "pomegranate", "soybean", "sorghum", "sugarcane"].sort());
eq("kharif unfit count", k.unfit, 30);
eq("rabi keeps rice good", tiers("rabi").good.includes("rice"), true);
const z = tiers("zaid");
eq("zaid good empty", z.good, []);
eq("zaid rice marginal", z.marginal.includes("rice"), true);
eq("no place abstains", advisor.advise(buildRequest({ ...EMPTY_FIELD, land: "wet" }, "kharif", null)).abstained, true);
// state knowledge: opt-in, must leave the national answer untouched
const st = advisorFor(field, "state").advise(buildRequest(field, "kharif", null));
const nat = advisor.advise(buildRequest(field, "kharif", null));
eq("Tamil Nadu has a state matrix", hasStateKnowledge("Tamil Nadu"), true);
eq("national mode is unchanged", advisorFor(field, "national").advise(buildRequest(field, "kharif", null)).advice.map((a) => a.crop + a.tier).join(), nat.advice.map((a) => a.crop + a.tier).join());
eq("state mode changes the answer", st.advice.map((a) => a.crop + a.tier).join() !== nat.advice.map((a) => a.crop + a.tier).join(), true);
console.log("state mode, Chennai wet land, Kharif: suits well =", st.advice.filter((a) => a.tier === "good").map((a) => a.crop).join(", ") || "none", "| with care =", st.advice.filter((a) => a.tier === "marginal").map((a) => a.crop).join(", "));
const ricePct = stateShare("Tamil Nadu", "rice");
eq("rice is a major crop in Tamil Nadu (share 15-60%)", ricePct !== null && ricePct > 15 && ricePct < 60, true);
eq("apple is rarely grown in Tamil Nadu", (stateShare("Tamil Nadu", "apple") ?? 99) < 0.5, true);
eq("a crop missing from the records has no figure", stateShare("Tamil Nadu", "watermelon"), null);
console.log("Tamil Nadu rice share:", ricePct, "%");
if (failed) process.exit(1);
console.log("all engine acceptance checks passed");
