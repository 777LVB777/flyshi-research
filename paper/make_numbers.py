"""Regenerate the manuscript macros and vector plots with Python 3 and Git.

Run from the flyshi-research checkout root: python3 paper/make_numbers.py
Reads Git blobs, never private files or individual market/job records.
The two result sets postdate the frozen simulation code.
"""
import hashlib
import json
import re
import subprocess
from pathlib import Path

PAPER = Path(__file__).resolve().parent
ROOT = PAPER.parent
RESULTS = "6481860bcb249ab0a669738064ed34d221040ba5"
FROZEN = "phase2-frozen"
MB = "repro/mushroom_body/results/"
REAL = "repro/real_market/results/phase2_0777ae92f0dd/"
LEARN = MB + "first_learning_6fea97ac91/"
SYN = MB + "synthetic_market_a325e6b206/"
macros = {}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def blob(path, ref=RESULTS):
    return git("show", f"{ref}:{path}")


def aggregate(path):
    return json.loads(blob(path))


def put(name, value):
    if name in macros or not name.isalpha():
        raise ValueError(name)
    macros[name] = str(value)


def number(name, value, fmt="g"):
    put(name, format(value, fmt))


def interval(name, stat):
    for key in ("estimate", "lower", "upper"):
        number(name + key.title(), stat[key], ".4f")


def extract(name, source, pattern, fmt="g"):
    match = re.search(pattern, source, re.M)
    if not match:
        raise ValueError(f"Missing specification for {name}")
    number(name, float(match[1].replace("_", "").replace(",", "")), fmt)


learning = aggregate(LEARN + "verdict.json")
cue_config = aggregate(LEARN + "config.json")
synthetic = aggregate(SYN + "verdict_phase1.json")
historical = aggregate(REAL + "verdict.json")
manifest = aggregate(REAL + "hashes.json")
if git("rev-parse", FROZEN + "^{}") != manifest["code_commit"]:
    raise ValueError("Frozen tag and run manifest disagree")

verdict_bytes = subprocess.check_output(
    ["git", "show", f"{RESULTS}:{REAL}verdict.json"], cwd=ROOT
)
if hashlib.sha256(verdict_bytes).hexdigest() != manifest["verdict_sha256"]:
    raise ValueError("Historical verdict does not match the committed result manifest")

spec = blob("docs/design/phase2-preregistration.md", FROZEN)
cue_spec = blob("docs/design/first-learning-test.md", FROZEN)
params = blob("src/flyshi_research/learning/params.py", FROZEN)
synth = blob("src/flyshi_research/learning/synthetic_market.py", FROZEN)
generator = blob("src/flyshi_research/simulator.py", FROZEN)
iso = blob("src/flyshi_research/evaluation/isotonic_comparator.py", FROZEN)
data = blob("src/flyshi_research/realdata/polymarket.py", FROZEN)

for name, ref in {
    "CueSpec": "89a30f1", "CueVerdict": "1e1a9f7", "SynSpec": "ce5afaf",
    "SweepLock": "5236eb3", "SweepRun": "5490da9", "Budget": "fab0ab3",
    "IgnitionAudit": "52fef31", "GateCode": "a686626", "ListFreeze": "f057f90",
    "RealSpec": "2431535", "SignOff": "227fdc2", "Independence": "b331797",
    "FrozenCode": FROZEN, "SynVerdict": "9d2ee5f", "SynReport": "36f24c6",
    "RealVerdict": "88152c7", "RealReport": "9baf75f",
}.items():
    put(name + "Hash", git("rev-parse", "--short=7", ref + "^{}"))
    put(name + "Date", git("show", "-s", "--format=%as", ref + "^{}"))

put("RealDocDate", re.search(r"Written ([\d-]+)", spec)[1])
put("FrozenTag", FROZEN)
put("ModelName", "GPT-5.6-terra")
put("AccessDate", "2026-11-29")
# Canonical public addresses are stable even when regenerated from a fork.
put("RepoAddress", "github.com/777LVB777/flyshi-research")
put("SiteAddress", "777lvb777.github.io/flymarket/")
put("PhaseSyn", re.search(r"### Phase (\d+) \(gate arms", blob("docs/design/synthetic-market-experiment.md"))[1])
put("PhaseReal", re.search(r"phase(\d+)", FROZEN)[1])
put("FlyVersion", re.search(r"FlyWire v(\d+)", blob("docs/reproduction/mushroom_body_check.md"))[1])
put("PunishFamily", re.search(r"PPL\d", cue_spec)[0])
number("Pool", cue_config["kc_set_size"])
number("CueRate", cue_config["cue_rate_hz"])
number("CueTrials", cue_config["test_trials"])
number("CueSeeds", len(cue_config["test_seeds"]))
number("CueTrain", cue_config["n_training"])
number("Duration", cue_config["test_duration_ms"], ",.0f")
number("Dominance", cue_config["compartment_threshold_pct"])
for name, key in [("Eta","learning_rate"), ("FloorFrac","floor_fraction"), ("Drift","drift_rate"),
                  ("Active","kc_active_threshold_hz"), ("RefHz","kc_rate_ref_hz")]:
    number(name, cue_config["plasticity"][key])
extract("MbonCount", cue_spec, r"over all (\d+) MBON")
extract("NoiseFactor", cue_spec, r"T = (\d+)σ")
extract("MinRate", params, r"min_rate_hz: float = ([\d.]+)")
extract("MaxRate", params, r"max_rate_hz: float = ([\d.]+)")
extract("DaysCap", params, r'FeatureSpec\("time_to_resolution", 0.0, ([\d.]+)')
extract("Neutral", data, r"SIGNAL_MIDPOINT = ([\d.]+)")
number("NeutralRate", (float(macros["MinRate"]) + float(macros["MaxRate"]))/2)
for name, field in [("Scale","score_scale"), ("Fee","fee_per_trade"), ("Spread","spread"),
                    ("IgnHz","ignition_active_hz"), ("PriceNoise","price_deviation")]:
    extract(name, synth, rf"{field}: float = ([\d.]+)")
number("IgnPct", 100 * float(re.search(r"ignition_spread_fraction: float = ([\d.]+)", synth)[1]))
for name, key in [("LatentLo","TRUE_PROBABILITY_LOW"),("LatentHi","TRUE_PROBABILITY_HIGH"),
                  ("QuoteLo","PRICE_FLOOR"),("QuoteHi","PRICE_CEILING")]:
    extract(name, generator, rf"^{key} = ([\d.]+)")
bounds = re.search(r"distractor = rng.uniform\(([\d.]+), ([\d.]+)\)", generator)
put("DistLo", bounds[1])
put("DistHi", bounds[2])
extract("SelectionFloor", data, r"MIN_FINAL_VOLUME_USDC = ([\d_.]+)", ",.0f")
extract("Lookback", data, r"RECENT_CHANGE_WINDOW = timedelta\(hours=(\d+)")
extract("Pseudo", iso, r"PSEUDO_COUNT = ([\d.]+)")
extract("Folds", iso, r"CV_FOLDS = (\d+)")
put("SplitDay", re.search(r"resolved before ([\d-]+)", spec)[1])
window = re.search(r"Test: .*?\[([\d-]+), ([\d-]+)\)", spec)
put("TestStart", window[1])
put("TestEnd", window[2])
extract("MdeFactor", spec, r"MDE = ([\d.]+)")
ideal = re.search(
    r"\| 0\.4 \| ([\d.]+) \| ([\d.]+) \|.*?\| 0\.8 \| ([\d.]+).*?\| 1\.0 \| ([\d.]+)",
    blob("docs/design/synthetic-market-experiment.md", FROZEN), re.S,
)
if not ideal:
    raise ValueError("Missing preregistered ideal-forecaster calculations")
for name, value in zip(("IdealWeak", "IdealWeakPower", "IdealStrong", "IdealOracle"), ideal.groups()):
    number(name, float(value), ".4f" if name != "IdealWeakPower" else ".2f")
extract("TrainChain", spec, r"(\d+) training markets, then")
extract("TestChain", spec, r"then (\d+) test")
number("Chains", len([k for k in manifest["job_files_sha256"] if k.startswith("real_profit_")]))
number("NReal", historical["n_test_markets"], ",d")
number("RealTrainTotal", int(macros["Chains"])*int(macros["TrainChain"]), ",d")
number("CVSize", historical["comparator"]["n_train"], ",d")
number("CVRaw", historical["comparator"]["cv_brier_raw"], ".5f")
number("CVFit", historical["comparator"]["cv_brier_calibrated"], ".5f")
gate = historical["gate"]
stat = gate["profit_improvement_vs_comparator"]
number("Confidence", stat["confidence_level"]*100)
number("Resamples", stat["n_resamples"], ",d")
put("GrossLabel", historical["gross_pnl"]["label"])
put("VerdictQuote", historical["readings"]["overall"].replace("_", r"\_"))
for name, key in [("CueNoise","sigma"),("Threshold","threshold"),("BThreshold","threshold_B")]:
    number(name, learning[key],".2f")
bars = []
for name,key in [("RewardA","main"),("OffCue","a_plasticity_off"),("RewardB","b_reward_b"),
                 ("PunishA","d_punish_a"),("RewardBoth","c_reward_both")]:
    value = (learning["reported_diagnostics"] if key == "c_reward_both" else learning["conditions"])[key]["delta"]
    bars.append(value)
    number(name, value, ".2f")
number("SparedB", learning["diagnostics"]["d_punish_a_cue_B_score_change"],".2f")

names = ("Null", "Weak", "Strong", "Oracle")
strengths = sorted(synthetic["strengths"], key=float)
if len(strengths) != len(names):
    raise ValueError("Unexpected strength grid")
forest = []
for name, strength in zip(names, strengths):
    item = synthetic["strengths"][strength]
    sensitivity = item["sensitivity_excluding_ignited"]
    if name == "Null":
        number("NSyn", sensitivity["n_test_markets"],",d")
        number("SynSeeds", sensitivity["n_test_markets"]//int(macros["TestChain"]))
    put(name+"Strength",strength)
    c = item["circuit"]
    bs = c["profit"]["calibrated"]["brier_score"]
    number(name+"Profit",bs,".4f")
    number(name+"Off",c["learning_off"]["calibrated"]["brier_score"],".4f")
    number(name+"Price",bs+item["profit_improvement_vs_market"]["estimate"],".4f")
    pair = []
    for arm,key in [("Market","profit_improvement_vs_market"),("Fixed","profit_improvement_vs_learning_off")]:
        interval(name+arm,item[key])
        interval(name+"Clean"+arm,sensitivity[key])
        pair.append(item[key])
    forest.append((strength, pair))
    number(name+"Remain",sensitivity["n_remaining"],",d")
    for arm,key in [("Trained","profit"),("Fixed","learning_off")]:
        exposure=item["ignition_exposure"][key]
        for group in ("train","test"):
            number(name+arm+group.title(),exposure[group+"_decisions_with_ignited_framing"],",d")
    if name != "Null":
        interval(name+"Secondary",item["secondary_profit_vs_strength0"]["improvement"])

forest.append(("Real markets",[gate["profit_improvement_vs_comparator"],gate["profit_improvement_vs_learning_off"]]))
for group,block in [("Real",gate),("Volume",historical["high_volume_subset"]),("Clean",historical["sensitivity_excluding_ignited"])]:
    for key,title in [("comparator","Market"),("learning_off","Fixed")]:
        interval(group+title,block["profit_improvement_vs_"+key])
interval("Shuffle",gate["null_improvement_vs_comparator"])
for label,key in [("Market","vs_comparator"),("Fixed","vs_learning_off")]:
    for field,title in [("mde","MDE"),("sigma_d","SD")]:
        number(label+title,historical["realised"][key][field],".4f")
number("VolumeCut",historical["high_volume_subset"]["threshold_usdc"],",.0f")
number("VolumeN",historical["high_volume_subset"]["n"],",d")
number("CleanN",historical["sensitivity_excluding_ignited"]["n_remaining"],",d")
number("Excluded",historical["sensitivity_excluding_ignited"]["n_excluded"],",d")
for name,key in [("Trained","profit"),("Fixed","learning_off"),("Shuffled","null_permuted")]:
    number(name+"Brier",historical["brier_test"][key],".4f")
    for group in ("train","test"):
        number(name+group.title(),historical["ignition_exposure"][key][group+"_decisions_with_ignited_framing"],",d")
    gross=historical["gross_pnl"]["per_arm"][key]
    number(name+"Total",gross["total"],".2f")
    for field in ("trades","abstentions"):
        number(name+field.title(),gross[field],",d")
    interval(name+"Gross",gross["per_market_ci"])
number("PriceBrier",historical["brier_test"]["raw_price"],".4f")

(PAPER/"numbers.tex").write_text("% Generated by make_numbers.py from committed sources.\n"+
    "".join(rf"\newcommand{{\{name}}}{{{value}}}" + "\n" for name,value in macros.items()))


# Native LaTeX picture objects keep the plots vector-based with no graphics dependency.
def draw(filename, width, height, elements):
    body = "\n".join(elements)
    (PAPER / "figures" / filename).write_text(
        "% Generated from aggregate verdicts by make_numbers.py\n"
        + r"\begingroup\setlength{\unitlength}{1pt}\scriptsize" + "\n"
        + rf"\begin{{picture}}({width},{height})" + "\n" + body
        + "\n" + r"\end{picture}\endgroup" + "\n"
    )


def at(x, y, obj):
    return rf"\put({x:.2f},{y:.2f}){{{obj}}}"


def rect(x, y, w, h, color):
    return at(x, y, rf"\color{{{color}}}\rule{{{w:.2f}pt}}{{{h:.2f}pt}}")


def label(x,y,txt,anchor="l"):
    return at(x,y,rf"\makebox(0,0)[{anchor}]{{{txt}}}")


def tick(value):
    return "$" + f"{value:g}" + "$"


def learning_plot():
    center, scale = 209, .63
    out = []
    axis_y = 20
    for value in range(-150,151,50):
        x = center + scale*value
        out.extend([rect(x,axis_y,0.35,88,"black!18"),label(x,12,tick(value),"c")])
    for i,(title,value) in enumerate(zip(
        ["Reward A","Learning off","Reward B","Punish A","Reward both*"],bars)):
        y = 100-i*17
        x = center + scale*value
        out.append(label(2,y,title))
        if value:
            out.append(rect(min(x,center),y-3,abs(x-center),6,"inkblue" if i<4 else "black!46"))
        else:
            out.append(at(center,y,r"\makebox(0,0){$\bullet$}"))
    out.append(rect(center,axis_y,.6,86,"black"))
    out.append(label(center,0,r"Change in mean cue score difference (Hz)","c"))
    draw("learning.tex",330,111,out)


def improvement_plot():
    left, span, lower, upper = 98,221,-0.05,0.005
    def position(v):
        return left + span*(v-lower)/(upper-lower)
    out = []
    for v in (-.05,-.04,-.03,-.02,-.01,0):
        x=position(v)
        out.extend([rect(x,22,.45,120,"black" if v==0 else "black!18"),label(x,13,tick(v),"c")])
    for i,(name,pair) in enumerate(forest):
        y=133-i*22-(5 if i==4 else 0)
        out.append(label(2,y,("Synthetic, $s="+name+"$") if i<4 else name))
        for k,stat in enumerate(pair):
            row=y+(3 if k==0 else -3)
            color="inkblue" if k==0 else "black"
            lo,hi,est=[position(stat[j]) for j in ("lower","upper","estimate")]
            out.extend([rect(lo,row-.4,hi-lo,.8,color),rect(lo,row-2,.5,4,color),
                        rect(hi,row-2,.5,4,color)])
            if k==0:
                out.append(at(est,row,r"\makebox(0,0){\color{inkblue}$\bullet$}"))
            else:
                out.append(rect(est-1.8,row-1.8,3.6,3.6,color))
    out.extend([label(100,154,r"\textcolor{inkblue}{$\bullet$} Price comparator"),
                label(216,154,r"\rule{3.6pt}{3.6pt} Learning off"),
                label(206,0,"Mean paired Brier improvement","c")])
    draw("improvements.tex",331,162,out)


learning_plot()
improvement_plot()
