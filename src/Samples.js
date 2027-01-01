// Made-up readings: the five scenarios of docs/prototype.html. The app shows them in full screen when asked, and says "Sample data" on every page.
// ES5 only, as Health.js.

var EVENTS = [["Center screen working again", "Today, 1:51 PM"], ["Center screen went black", "Today, 1:19 PM"]];
var GOOD_TIRES = [2480, 2480, 2410, 2410]; // mbar: 36, 36, 35, 35 psi

function sample(name, codes, tires, fuel, volts, evidence) {
  return { name: name, reading: { tires: tires, open: [], obd: codes ? { codes: codes } : null }, evidence: evidence,
    log: [[!codes ? "Adapter not found" : codes.length ? "Scan found " + codes.join(", ") : "Scan found no codes", "Today, 2:18 PM"]].concat(EVENTS),
    now: [["Fuel", fuel + "%"], ["Battery, engine off", volts || "Not checked"], ["Mileage", "74,951 mi"]] };
}

var SAMPLES = [
  sample("Your scan", ["P0111"], GOOD_TIRES, 47, "12.5 V",
    { P0111: [["Intake air, cold start", "97 °F"], ["Outside air", "58 °F"], ["Coolant, cold start", "60 °F"]] }),
  sample("Low tire", [], [2480, 1860, 2410, 2410], 47, "12.5 V", { tire1: [["Now", "27 psi"]] }),
  sample("Weak battery", ["P0562"], GOOD_TIRES, 31, "11.7 V",
    { P0562: [["Engine off", "11.7 V"], ["Engine running", "14.1 V"], ["Lowest while cranking", "8.9 V"]] }),
  sample("Misfire", ["P0302"], GOOD_TIRES, 62, "12.5 V",
    { P0302: [["Misfires, cylinder 2", "148"], ["Misfires, other cylinders", "0 to 2"], ["Engine at idle", "Rough"]] }),
  sample("No adapter", null, GOOD_TIRES, 47, "", {})
];

if (typeof module !== "undefined") module.exports = { SAMPLES: SAMPLES };
