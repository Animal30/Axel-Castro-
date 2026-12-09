"""Analiza ganchos y tiempos con las herramientas del proyecto (ig-reel) y limpia tipografía (ig-human).
Limitación: las herramientas buscan marcadores en inglés. En español solo se usan LARGO y CONCRECIÓN (ganchos)
y el tiempo estimado (guiones). Los demás puntajes se ignoran a propósito.
Uso: python3 analizar.py  ->  escribe analisis.json
"""
import json, pathlib, subprocess, sys, tempfile, unicodedata
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from contenido import PIEZAS

SK = pathlib.Path("/home/user/Axel-Castro-/.claude/skills")
HS, BT = SK / "ig-reel/hookscore.py", SK / "ig-reel/beats.py"
HUM, DET = SK / "ig-human/humanize.py", SK / "ig-human/detect.py"
WPM = 185  # ritmo de habla en español, más rápido que el valor por defecto


def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return s.replace("¿", "").replace("¡", "")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout, r.stderr


def hook_scores(h):
    out, _ = run(["python3", str(HS), "--hook", norm(h), "--json"])
    d = json.loads(out)
    return {"largo": d["checks"]["LENGTH"]["score"], "largo_detalle": d["checks"]["LENGTH"]["detail"],
            "concrecion": d["checks"]["SPECIFICITY"]["score"]}


def segunda_persona(h):
    t = " " + norm(h).lower() + " "
    marcas = [" vos ", " tu ", " tus ", " te ", " tenes ", " queres ", " vendes ", " pedis ", " compras ", " importas ",
              " sabes ", " mira ", " escucha ", " frena ", " revisa ", " hace ", " segui ", " dejaste ", " pensaste ",
              " elegi ", " paga ", " ordena "]
    return any(m in t for m in marcas) or t.strip().endswith("?")


res = {}
for p in PIEZAS:
    rec = {"hooks": []}
    es_carrusel = p["formato"] == "Carrusel"
    for h in p["hooks"]:
        if es_carrusel:
            rec["hooks"].append({"texto": h, "palabras": len(h.split())})
        else:
            s = hook_scores(h)
            s.update({"texto": h, "segunda_persona": segunda_persona(h)})
            rec["hooks"].append(s)
    if p["core"]:
        texto = p["hooks"][0] + "\n" + "\n".join(l for _, l in p["core"])
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write(norm(texto))
            path = f.name
        out, _ = run(["python3", str(BT), path, "--wpm", str(WPM), "--target", str(p["dur"]), "--json"])
        try:
            d = json.loads(out)
            rec["tiempo"] = {"total_s": d.get("total_seconds") or d.get("total") or d.get("duration"), "crudo": d if len(out) < 4000 else "ver beats.py"}
        except Exception:
            rec["tiempo"] = {"error": out[:200]}
        # tipografía y rastro de máquina sobre el texto original
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write(texto + "\n" + p["caption"])
            path2 = f.name
        out, _ = run(["python3", str(DET), path2, "--json"])
        try:
            dd = json.loads(out)
            rec["huella"] = dd.get("checks", {}).get("FINGERPRINT", dd.get("FINGERPRINT"))
        except Exception:
            rec["huella"] = None
    res[p["id"]] = rec

pathlib.Path(__file__).with_name("analisis.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))

print("GANCHOS (largo = ideal 5 a 12 palabras)")
for pid, rec in res.items():
    for i, h in enumerate(rec["hooks"]):
        if "largo" in h:
            print(f'  P{pid} #{i+1} largo={h["largo"]:>5} concreción={h["concrecion"]:>5} 2da persona={h["segunda_persona"]} | {h["texto"]}')
print("\nTIEMPOS (objetivo vs estimado a %d ppm)" % WPM)
for p in PIEZAS:
    if p["core"]:
        t = res[p["id"]].get("tiempo", {})
        print(f'  P{p["id"]} objetivo={p["dur"]}s -> {t.get("total_s") if "total_s" in t else t}')
