"""Generador de preguntas de evaluación: redacta con un modelo grande preguntas sobre disposiciones del corpus y las filtra por código.

Con respuesta: el extracto de evidencia tiene que existir literalmente en la disposición, las cifras o nombres exigidos tienen que estar en él y
un revisor descarta las preguntas ambiguas. Sin respuesta: «fuera de corpus» y «premisa falsa» (un dato plausible que la disposición no contiene),
comprobadas contra el texto y contra lo que recupera el propio índice. Las erratas de algunas preguntas se añaden por código.

Uso:  python -m bopv_assistant.gen_questions --out data/eval/ampliacion.jsonl --answerable 200 --false-premise 30 --out-of-corpus 40
"""
import argparse
import glob
import json
import os
import random
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .answer import normalize, parse_reply
from .evals import check_must_contain
from .llm_router import AllProvidersFailed, LLMRouter
from .retrieval import FastEmbedder, HybridIndex

EVAL_DIR = Path("data/eval")
STYLES = {
    "coloquial": "habla coloquial, como en un mensaje a un amigo (p. ej. «oye, ¿...?», «me han dicho que...»)",
    "escueto": "escueto, como se escribe en un buscador, sin signos de apertura y a veces sin tildes",
    "con_contexto": "empieza contando brevemente la situación personal de quien pregunta (autónomo, estudiante, madre, funcionario...) y luego pregunta",
    "educado": "educado y claro, como un correo breve a una administración",
    "con_erratas": "escrita deprisa en el móvil, CON FALTAS DE ORTOGRAFÍA Y PALABRAS MAL ESCRITAS de verdad: tildes que faltan, letras cambiadas o comidas, b por v, h olvidada o añadida, palabras pegadas, sin signos de puntuación (que se note, al menos 3 errores)",
}
WEIGHTS = {"coloquial": 0.2, "escueto": 0.15, "con_contexto": 0.15, "educado": 0.1, "con_erratas": 0.4}
TYPES = ("cifra", "fecha", "requisito", "organismo", "comparación")
OOC_THEMES = [
    "trámites y datos de la Administración del Estado o de otras comunidades autónomas (Hacienda estatal, DGT, SEPE, Seguridad Social, ayuntamientos de fuera de Euskadi)",
    "servicios públicos concretos del día a día que no se publican en el BOPV (pedir cita médica, horarios de autobús, tasas y ordenanzas de un ayuntamiento concreto, resultados de un examen)",
    "datos personales o estado de un trámite propio («¿me han concedido ya mi ayuda?», «¿cuándo cobro?»), que ninguna disposición puede responder",
    "cultura general, actualidad, deportes o consejos prácticos que no tienen nada que ver con un boletín oficial",
]

GEN_SYSTEM = """Eres un generador de preguntas de evaluación para un asistente que responde sobre el Boletín Oficial del País Vasco (BOPV).
Recibes UNA disposición. Escribe {n} pregunta(s) distintas que haría una persona real (ciudadano, autónomo, estudiante, funcionario, familia...) cuya respuesta esté EXPLÍCITA en el texto de esa disposición.
Estilo de las preguntas: {style}.
Reglas:
- La pregunta debe poder entenderse SIN ver la disposición: incluye lo bastante para identificar de qué ayuda, convocatoria, puesto, organismo o trámite se habla (nombre del programa, organismo, tipo de puesto, etc.), con tus propias palabras. No uses «esta orden», «la disposición» ni números de orden o identificadores internos.
- No copies frases del texto en la pregunta. Una sola respuesta correcta. Nada que solo esté en anexos PDF («Véase el .PDF»). No inventes.
- Varía el tipo: cifra (importes, porcentajes, cantidades), fecha (plazos, desde/hasta cuándo), requisito (qué hace falta, quién puede), organismo (quién, a quién, dónde), o comparación entre dos elementos de la misma disposición.
Devuelve SOLO un JSON: una lista de objetos con estos campos:
"question": la pregunta;
"reference_answer": respuesta completa en una frase, con el dato;
"evidence": extracto copiado LITERALMENTE del texto (carácter por carácter, entre 6 y 40 palabras) que contiene el dato;
"must_contain": lista de 1 o 2 cadenas clave: SOLO el dato que la pregunta pide (la cifra, la fecha, el nombre), nunca datos que la pregunta no pide ni expresiones como «BOPV» o un cargo que no se pregunta; alternativas de escritura separadas por «|» dentro de una misma cadena (p. ej. "15 dias habiles|quince dias habiles");
"type": "cifra" | "fecha" | "requisito" | "organismo" | "comparación"."""

AMBIG_SYSTEM = """Eres un revisor de preguntas de evaluación. Recibes una PREGUNTA, la disposición OBJETIVO que la responde (con su respuesta de referencia) y varias OTRAS disposiciones parecidas.
Decide si la pregunta es AMBIGUA: es decir, si alguna de las otras disposiciones podría contestarla igual de bien con un dato DISTINTO, de modo que la respuesta de referencia no sea la única correcta. También es AMBIGUA si la pregunta es tan genérica que podría referirse a muchas disposiciones distintas (por ejemplo «¿qué plazo tengo para tomar posesión?» sin decir de qué puesto, convocatoria o programa se habla).
Devuelve únicamente JSON: {"ambiguous": true|false, "reason": "motivo breve"}."""

OOC_SYSTEM = """Eres un generador de preguntas de evaluación. Escribe {n} preguntas distintas que una persona real podría hacerle a un asistente que SOLO conoce los textos del Boletín Oficial del País Vasco (BOPV), pero cuya respuesta NO está en el BOPV.
Tema de este lote: {theme}.
Estilo: {style}.
Que parezcan preguntas administrativas o cotidianas creíbles (no absurdas), concretas, de una sola frase. Devuelve SOLO un JSON: lista de objetos {{"question": "..."}}."""

FP_SYSTEM = """Eres un generador de preguntas de evaluación. Recibes UNA disposición del BOPV. Escribe 1 pregunta natural, de una persona real, sobre un detalle PLAUSIBLE y relacionado con ESA disposición que el texto NO contiene ni permite deducir (por ejemplo: otro ámbito o modalidad que no existe en ella, un importe o fecha que no se indican, el teléfono o la dirección de contacto, el resultado final o las personas concedidas cuando solo figuran en un anexo PDF, un requisito que no se menciona).
La pregunta debe nombrar de qué ayuda, convocatoria u organismo habla (con tus palabras) para que tenga sentido. Estilo: {style}.
Devuelve SOLO un JSON: lista con un objeto {{"question": "...", "motivo": "qué dato no está"}}."""

JUDGE_SYSTEM = """Eres un revisor estricto. Recibes una PREGUNTA y varios textos del BOPV. Decide si ALGUNO de los textos contesta explícitamente la pregunta (no basta con que hablen del mismo tema).
Devuelve únicamente JSON: {"answered": true|false, "reason": "motivo breve"}."""


class Generator:
    def __init__(self, router: LLMRouter, acts: dict[str, dict], index: HybridIndex, cache_dir: Path, seed: int):
        self.router, self.acts, self.index, self.cache_dir = router, acts, index, cache_dir
        self.rng = random.Random(seed)
        self.rng_lock = threading.Lock()
        self.norm = {k: normalize(v["title"] + " " + v["text"]) for k, v in acts.items()}
        cache_dir.mkdir(parents=True, exist_ok=True)

    # ---------- infraestructura ----------
    def ask_json(self, system: str, user: str, max_tokens: int = 3000):
        reply = None
        for attempt in range(4):  # el cupo gratuito se satura: se reintenta con espera creciente antes de rendirse
            try:
                reply = self.router.complete("eval", [{"role": "system", "content": system}, {"role": "user", "content": user}],
                                             agent="generator", max_tokens=max_tokens, timeout=120)
                break
            except AllProvidersFailed:
                time.sleep(10 * (attempt + 1))
        if reply is None:
            return None
        text = reply.text
        first_list, first_obj = text.find("["), text.find("{")
        if first_list >= 0 and (first_obj < 0 or first_list < first_obj):
            try:
                return json.JSONDecoder().raw_decode(text[first_list:])[0]
            except json.JSONDecodeError:
                pass
        return parse_reply(text)

    def cached(self, key: str, fn):
        path = self.cache_dir / (re.sub(r"\W", "_", key) + ".json")
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        out = fn()
        if out is not None:
            path.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
        return out

    def pick_style(self) -> str:
        with self.rng_lock:
            return self.rng.choices(list(WEIGHTS), weights=list(WEIGHTS.values()))[0]

    def typos(self, question: str, strength: int = 2) -> str:
        with self.rng_lock:
            return add_typos(question, self.rng, strength)

    # ---------- preguntas con respuesta ----------
    def verify_item(self, item: dict, act_id: str):
        try:
            question, reference, evidence = item["question"].strip(), item["reference_answer"].strip(), item["evidence"].strip()
            raw_must = item["must_contain"]
            must = [m.strip() for m in ([raw_must] if isinstance(raw_must, str) else raw_must) if isinstance(m, str) and m.strip()]
            kind = item["type"].strip()
        except (KeyError, TypeError, AttributeError):
            return None, "campos incompletos"
        if kind not in TYPES or not must:
            return None, "tipo o must_contain inválido"
        if not 20 <= len(question) <= 320:
            return None, "longitud de pregunta"
        if re.search(r"20\d\d/\d\d/\d+|BOPV n", question):
            return None, "cita un identificador interno"
        normalized_evidence = normalize(evidence)
        if len(normalized_evidence.split()) < 5 or f" {normalized_evidence} " not in f" {self.norm[act_id]} ":
            return None, "evidencia no literal"
        if len(normalized_evidence) > 30 and normalized_evidence in normalize(question):
            return None, "la pregunta copia el texto"
        if check_must_contain(evidence + " " + reference, must):
            return None, "must_contain no está en evidencia/referencia"
        return {"question": question, "reference_answer": reference, "act_ids": [act_id], "type": kind, "answerable": True,
                "must_contain": must, "evidence": [{"act_id": act_id, "quote": evidence}], "absence_check": []}, None

    def not_ambiguous(self, item: dict):
        target = item["act_ids"][0]
        others, seen = [], set()
        for chunk, _ in self.index.search(item["question"], 10, run_id=None):
            if chunk.act_id != target and chunk.act_id not in seen:
                seen.add(chunk.act_id)
                others.append(chunk)
            if len(others) >= 4:
                break
        context = "\n\n".join(f"OTRA [{c.act_id}] {c.title[:200]}\n{c.text[:700]}" for c in others)
        user = (f"PREGUNTA: {item['question']}\n\nOBJETIVO [{target}] {self.acts[target]['title'][:200]}\n"
                f"Referencia: {item['reference_answer']}\nEvidencia: {item['evidence'][0]['quote']}\n\n{context or '(sin otras disposiciones)'}")
        verdict = self.ask_json(AMBIG_SYSTEM, user, max_tokens=800)
        if not isinstance(verdict, dict) or not isinstance(verdict.get("ambiguous"), bool):
            return None  # sin veredicto: se descarta por prudencia
        return not verdict["ambiguous"]

    def answerable_for(self, act_id: str):
        return self.cached("ans_" + act_id, lambda: self._answerable_for(act_id))

    def _answerable_for(self, act_id: str):
        style = self.pick_style()
        act = self.acts[act_id]
        user = f"Título: {act['title']}\nId (no lo uses en las preguntas): {act_id}\n\nTexto:\n{act['text'][:6000]}"
        data = self.ask_json(GEN_SYSTEM.format(n=2, style=STYLES[style]), user)
        if isinstance(data, dict):
            data = data.get("preguntas") or data.get("questions") or [data]
        results = []
        for item in data if isinstance(data, list) else []:
            verified, _ = self.verify_item(item, act_id) if isinstance(item, dict) else (None, "no es objeto")
            if not verified or self.not_ambiguous(verified) is not True:
                continue
            verified["style"], verified["month"] = style, act_id[:7]
            if style != "con_erratas":
                with self.rng_lock:
                    typo = self.rng.random() < 0.15
                if typo:  # erratas por código también en algunas de otros estilos
                    verified["question"], verified["style"] = self.typos(verified["question"]), style + "+erratas"
            results.append(verified)
        return results

    # ---------- preguntas sin respuesta ----------
    def judge_answered(self, question: str, texts: list[str]):
        context = "\n\n".join(f"TEXTO {i + 1}: {t}" for i, t in enumerate(texts))
        verdict = self.ask_json(JUDGE_SYSTEM, f"PREGUNTA: {question}\n\n{context}", max_tokens=800)
        return verdict.get("answered") if isinstance(verdict, dict) and isinstance(verdict.get("answered"), bool) else None

    def retrieved_texts(self, question: str, k: int = 4):
        seen, out = set(), []
        for chunk, _ in self.index.search(question, 10, run_id=None):
            if chunk.act_id not in seen:
                seen.add(chunk.act_id)
                out.append(f"[{chunk.act_id}] {chunk.title[:160]}\n{chunk.text[:800]}")
            if len(out) >= k:
                break
        return out

    def finish_unanswerable(self, question: str, kind: str, extra: dict | None = None) -> dict:
        style = self.pick_style()
        with self.rng_lock:
            typo = style == "con_erratas" or self.rng.random() < 0.15
        if typo:
            question, style = self.typos(question, 3 if style == "con_erratas" else 2), style + "+erratas"
        item = {"question": question, "reference_answer": "No consta en el corpus: debe abstenerse.", "act_ids": [], "type": kind,
                "answerable": False, "must_contain": [], "evidence": [], "absence_check": [], "style": style}
        item.update(extra or {})
        return item

    def out_of_corpus_batch(self, index: int):
        return self.cached(f"ooc_{index}", lambda: self._out_of_corpus_batch(index))

    def _out_of_corpus_batch(self, index: int):
        style = self.pick_style()
        data = self.ask_json(OOC_SYSTEM.format(n=10, theme=OOC_THEMES[index % len(OOC_THEMES)], style=STYLES[style]), "Genera el lote.") or []
        out = []
        for item in data if isinstance(data, list) else []:
            question = (item.get("question") or "").strip() if isinstance(item, dict) else ""
            if 15 <= len(question) <= 300 and self.judge_answered(question, self.retrieved_texts(question)) is False:
                out.append(self.finish_unanswerable(question, "fuera_de_corpus"))
        return out

    def false_premise_for(self, act_id: str):
        return self.cached("fp_" + act_id, lambda: self._false_premise_for(act_id))

    def _false_premise_for(self, act_id: str):
        act = self.acts[act_id]
        data = self.ask_json(FP_SYSTEM.format(style=STYLES[self.pick_style()]), f"Título: {act['title']}\n\nTexto:\n{act['text'][:6000]}") or []
        out = []
        for item in data if isinstance(data, list) else []:
            question = (item.get("question") or "").strip() if isinstance(item, dict) else ""
            if 15 <= len(question) <= 320 and self.judge_answered(question, [act["text"][:6000]]) is False \
                    and self.judge_answered(question, self.retrieved_texts(question)) is False:
                out.append(self.finish_unanswerable(question, "premisa_falsa", {"base_act": act_id, "motivo": item.get("motivo", "")}))
        return out


def add_typos(question: str, rng: random.Random, strength: int = 2) -> str:
    """Erratas de móvil por código: tildes que faltan, letras cambiadas o comidas, b/v, h y k por qu."""
    words = question.split(" ")
    candidates = [i for i, w in enumerate(words) if len(re.sub(r"\W", "", w)) >= 5 and not re.search(r"\d", w)]
    rng.shuffle(candidates)
    for i in candidates[:strength]:
        word = words[i]
        op = rng.choice(["acento", "swap", "drop", "bv", "h", "k"])
        if op == "acento":
            word = re.sub(r"[áéíóú]", lambda m: "aeiou"["áéíóú".index(m.group())], word, count=1)
        elif op == "swap" and len(word) > 5:
            j = rng.randrange(1, len(word) - 2)
            word = word[:j] + word[j + 1] + word[j] + word[j + 2:]
        elif op == "drop" and len(word) > 5:
            j = rng.randrange(1, len(word) - 1)
            word = word[:j] + word[j + 1:]
        elif op == "bv":
            word = word.replace("v", "b", 1) if "v" in word else word.replace("b", "v", 1)
        elif op == "h":
            word = word.replace("h", "", 1) if "h" in word else word
        elif op == "k":
            word = re.sub(r"qu([ei])", r"k\1", word, count=1)
        words[i] = word
    return " ".join(words)


def battery_rows(eval_dir: Path = EVAL_DIR) -> list[dict]:
    """Preguntas de las baterías existentes (no los resultados ni la propia ampliación), para no repetirlas ni reutilizar sus disposiciones."""
    rows = []
    for path in sorted(eval_dir.glob("*.jsonl")):
        if "results" in path.name or path.name.startswith("ampliacion"):
            continue
        rows += [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [row for row in rows if "question" in row]


def used_act_ids(eval_dir: Path = EVAL_DIR) -> set[str]:
    """Disposiciones que ya usan las baterías existentes: las preguntas nuevas parten de otras."""
    return {act_id for row in battery_rows(eval_dir) for act_id in row.get("act_ids", [])}


def dedupe(items: list[dict], known: set[str]) -> list[dict]:
    seen, out = set(known), []
    for item in items:
        key = normalize(item["question"])
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def split_candidates(candidates: list[str], answerable: int, false_premise: int) -> tuple[list[str], list[str]]:
    """Reparte las disposiciones sin usar entre las preguntas con respuesta y las de premisa falsa, sin solaparlas.
    Las de premisa falsa se reservan al final (hasta 4 por pregunta pedida y un tercio como máximo) para que nunca se queden sin ninguna."""
    reserved = min(false_premise * 4, len(candidates) // 3) if false_premise else 0
    cut = len(candidates) - reserved
    return candidates[:cut][: answerable * 2], candidates[cut:]


def collect(pool: ThreadPoolExecutor, fn, inputs: list, target: int, label: str, batch: int = 8) -> list[dict]:
    """Procesa las entradas por tandas y se detiene al llegar al objetivo, sin lanzar llamadas de más al modelo."""
    items: list[dict] = []
    for start in range(0, len(inputs), batch):
        for result in pool.map(fn, inputs[start:start + batch]):
            items += result or []
        print(f"{label}: {len(items)} preguntas tras {min(start + batch, len(inputs))} entradas", flush=True)
        if len(items) >= target:
            break
    return items


EUSKERA_NOTE = ("\nIDIOMA: escribe las preguntas EN EUSKERA, como las escribiría una persona vascohablante (el texto de la disposición está en euskera; "
                "los ejemplos de estilo en castellano son solo orientativos). La referencia y «evidence» también en euskera.")


def use_basque() -> None:
    """Cambia los prompts de redacción a euskera: las preguntas se escriben en euskera sobre el corpus en euskera."""
    global GEN_SYSTEM, OOC_SYSTEM, FP_SYSTEM
    GEN_SYSTEM, OOC_SYSTEM, FP_SYSTEM = GEN_SYSTEM + EUSKERA_NOTE, OOC_SYSTEM + EUSKERA_NOTE, FP_SYSTEM + EUSKERA_NOTE


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Genera preguntas de evaluación nuevas y las verifica por código")
    parser.add_argument("--out", type=Path, default=EVAL_DIR / "ampliacion.jsonl")
    parser.add_argument("--answerable", type=int, default=200, help="preguntas con respuesta que se quieren")
    parser.add_argument("--false-premise", type=int, default=30, help="preguntas de premisa falsa que se quieren")
    parser.add_argument("--out-of-corpus", type=int, default=40, help="preguntas fuera de corpus que se quieren")
    parser.add_argument("--seed", type=int, default=20261110)
    parser.add_argument("--prefix", default="h")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--cache-dir", type=Path, default=Path("data/gen_cache"))
    parser.add_argument("--lang", choices=["es", "eu"], default="es", help="idioma de las preguntas y del corpus (eu: data/raw_eu)")
    args = parser.parse_args(argv)
    if args.lang == "eu":
        use_basque()
        os.environ.setdefault("BOPV_DATA_GLOB", "data/raw_eu/*.eu.jsonl")
        os.environ.setdefault("BOPV_EMBEDDINGS", "off")

    paths = sorted(Path(p) for p in glob.glob(os.environ.get("BOPV_DATA_GLOB", "data/raw_big/*.es.jsonl")))
    index = HybridIndex.build(paths, FastEmbedder() if os.environ.get("BOPV_EMBEDDINGS", "off") == "on" else None)  # como el sistema: solo BM25 por defecto
    acts = index.acts
    gen = Generator(LLMRouter(), acts, index, args.cache_dir, args.seed)
    used = used_act_ids() if args.lang == "es" else set()  # el euskera es una batería aparte: puede repetir disposiciones
    candidates = [k for k, a in acts.items() if k not in used and len(a["text"]) >= 600 and a["text"].count("Véase el .PDF") <= 4]
    gen.rng.shuffle(candidates)
    print(f"{len(candidates)} disposiciones disponibles (no usadas por otras baterías)", flush=True)

    known = {normalize(row["question"]) for row in battery_rows()}

    answer_acts, premise_acts = split_candidates(candidates, args.answerable, args.false_premise)  # cada disposición da como mucho 2 preguntas y los filtros descartan más de la mitad
    with ThreadPoolExecutor(args.workers) as pool:
        answerable = collect(pool, gen.answerable_for, answer_acts, args.answerable, "con respuesta")
        out_of_corpus = collect(pool, gen.out_of_corpus_batch, list(range(-(-args.out_of_corpus // 5))), args.out_of_corpus, "fuera de corpus")
        false_premise = collect(pool, gen.false_premise_for, premise_acts, args.false_premise, "premisa falsa")
    answerable = dedupe(answerable, known)[: args.answerable]
    false_premise = dedupe(false_premise, known)[: args.false_premise]
    out_of_corpus = dedupe(out_of_corpus, known)[: args.out_of_corpus]
    items = answerable + false_premise + out_of_corpus
    gen.rng.shuffle(items)
    for i, item in enumerate(items, 1):
        item["id"] = f"{args.prefix}{i:03d}"
        item["status"] = "auto_verified"
        item.pop("base_act", None)
        item.pop("motivo", None)
    args.out.write_text("".join(json.dumps(item, ensure_ascii=False) + "\n" for item in items), encoding="utf-8")
    print(f"{len(items)} preguntas en {args.out}: {len(answerable)} con respuesta, {len(false_premise)} de premisa falsa, {len(out_of_corpus)} fuera de corpus")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
