// Read-aloud with the phone's own text-to-speech. Never fails silently: reports whether a voice for the language exists.
function voicesFor(bcp47) {
  const all = window.speechSynthesis ? window.speechSynthesis.getVoices() : [];
  const base = bcp47.split("-")[0].toLowerCase();
  return all.filter((v) => v.lang && v.lang.toLowerCase().replace("_", "-").split("-")[0] === base);
}

export function voiceAvailable(bcp47) {
  return "speechSynthesis" in window && voicesFor(bcp47).length > 0;
}

export function speak(text, bcp47) {
  if (!("speechSynthesis" in window)) return false;
  const vs = voicesFor(bcp47);
  if (vs.length === 0) return false;
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.lang = vs[0].lang;
  u.voice = vs.find((v) => v.lang.replace("_", "-").toLowerCase() === bcp47.toLowerCase()) || vs[0];
  u.rate = 0.9;
  window.speechSynthesis.speak(u);
  return true;
}

export function stopSpeaking() {
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();
}

// Some browsers load voices asynchronously; resolve once they are known (or after a short wait).
export function voicesReady() {
  return new Promise((resolve) => {
    if (!("speechSynthesis" in window)) return resolve();
    if (window.speechSynthesis.getVoices().length) return resolve();
    const done = () => resolve();
    window.speechSynthesis.addEventListener("voiceschanged", done, { once: true });
    setTimeout(done, 800);
  });
}
