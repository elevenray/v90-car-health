// Scoring and diagnosis. ES5 only: the car's QML engine is Qt 5.1. No I/O here.
// A reading that is null or missing is "off" (not checked). It is never healthy.

var LOW_TIRE_MBAR = 2250; // first guess, about 32.6 psi. Compare with the door sticker.
var OFF = "off", OK = "ok", WARN = "warn", BAD = "bad";
var WHEELS = ["Front left", "Front right", "Rear left", "Rear right"]; // order not verified in this car
var OBD_SYSTEMS = ["Engine", "Ignition", "Fuel system", "Battery", "Exhaust"];
var NEVER_READ = ["Transmission", "Brakes and ABS", "Airbags"]; // until a source is proven

var CODES = {
  P0111: { system: "Engine", level: WARN, points: 12, name: "Intake air temperature reading looks wrong",
    urgency: "Check soon. Usually fine to keep driving if the car runs normally.",
    causes: ["Worn or dirty intake air temperature sensor", "Loose or corroded connector", "Clogged air filter or intake leak"],
    first: "After a cold night, compare intake, coolant and outside temperature. They should be close." },
  P0302: { system: "Ignition", level: BAD, points: 40, name: "Cylinder 2 is misfiring",
    urgency: "If the engine light is flashing, stop driving.",
    causes: ["Worn spark plug", "Failing ignition coil", "Injector or compression problem"],
    first: "Swap the coil with another cylinder and scan again." },
  P0562: { system: "Battery", level: WARN, points: 18, name: "System voltage is low",
    urgency: "Check this week. The car may not start.",
    causes: ["Aging battery", "Drained while parked", "Charging fault"],
    first: "Have the battery load tested." }
};

function known(v) { return typeof v === "number" && isFinite(v); }
function psi(mbar) { return Math.round(mbar / 68.9476); }
function worse(a, b) { var r = { off: 0, ok: 1, warn: 2, bad: 3 }; return r[b] > r[a] ? b : a; }

// reading: { tires: [mbar x4] | null, open: ["Tailgate"] | null, obd: { codes: ["P0111"] } | null }
function assess(reading) {
  var r = reading || {}, systems = {}, issues = [], i, score = null;
  var scanned = !!(r.obd && r.obd.codes instanceof Array);
  for (i = 0; i < OBD_SYSTEMS.length; i++) systems[OBD_SYSTEMS[i]] = scanned ? OK : OFF;
  for (i = 0; i < NEVER_READ.length; i++) systems[NEVER_READ[i]] = OFF;

  var got = 0, low = false;
  for (i = 0; i < 4; i++) {
    var p = r.tires ? r.tires[i] : null;
    if (!known(p) || p <= 0) continue; // 0 means no reading, not a flat tire
    got++;
    if (p < LOW_TIRE_MBAR) {
      low = true;
      issues.push({ id: "tire" + i, system: "Tires", level: WARN, points: 10, name: WHEELS[i] + " tire is low, " + psi(p) + " psi",
        urgency: "Add air soon.", causes: ["Slow leak", "Cold weather"], first: "Fill to the door sticker pressure and check again tomorrow." });
    }
  }
  systems.Tires = low ? WARN : got === 4 ? OK : OFF;
  systems.Doors = r.open instanceof Array ? (r.open.length ? WARN : OK) : OFF; // shown, never scored

  if (scanned) {
    var seen = {};
    for (i = 0; i < r.obd.codes.length; i++) {
      var id = r.obd.codes[i];
      if (seen.hasOwnProperty(id)) continue;
      seen[id] = true;
      var c = CODES.hasOwnProperty(id) ? CODES[id] : { system: "Engine", level: WARN, points: 10, name: "Unknown code " + id,
        urgency: "Look this code up before driving far.", causes: [], first: "Write down the code and any warning lights.", unknown: true };
      systems[c.system] = worse(systems[c.system], c.level);
      issues.push({ id: id, system: c.system, level: c.level, points: c.points, name: c.name, urgency: c.urgency,
        causes: c.causes, first: c.first, unknown: !!c.unknown });
    }
    score = 100;
    for (i = 0; i < issues.length; i++) score -= issues[i].points;
    if (score < 0) score = 0;
  }
  issues.sort(function (a, b) { return b.points - a.points || (a.id < b.id ? -1 : 1); });

  var unchecked = [], total = 0;
  for (var k in systems) { total++; if (systems[k] === OFF) unchecked.push(k); }
  return { score: score, systems: systems, issues: issues, unchecked: unchecked, checked: total - unchecked.length, total: total };
}

if (typeof module !== "undefined") module.exports = { assess: assess, psi: psi, CODES: CODES };
