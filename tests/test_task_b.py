import hashlib
import json
import os
import re
import tempfile
import time
import unittest
import zipfile
from collections import Counter
from pathlib import Path

from src.task_b_data import CONFIG, MANIFEST, SAMPLE, read, pack, select, unpack, segment, encode, sha
from src.task_b_evidence import (REF, claim_rows, scientific_counts, prompt, resolve, validate)
from src.task_b_inference import (export, Session, atomic, decode, execute, identity, lease, restore, share, snapshot)

CFG = read(CONFIG)


def fixture(i):
    p = f"DEV:{100+i}"
    return dict(paper_id=p,pmid=str(100+i),sentences=[
        dict(sid=p+":S01",text="In mice the value was 1.23 mg, not 2 mg."),
        dict(sid=p+":S02",text="Animals recovered.")])


def answer(**kw):
    f = dict(finding="Value was 1.23 mg", evidence_sentence_ids=["S01"])
    f.update(kw)
    return json.dumps(dict(findings=[f]))


class Data(unittest.TestCase):
    def test_manifest(self):
        m = read(MANIFEST)
        _, sample = select(m, CFG)
        self.assertEqual(sample, read(SAMPLE))
        self.assertEqual(Counter(x["year"] for x in sample["sample"]),dict.fromkeys(range(2023,2027),10))
        self.assertEqual(len({x["family"] for x in sample["sample"]}),40)
        m["records"].reverse()
        self.assertEqual(select(m,CFG)[1],sample)
        r = m["corpus_release"]
        r["main_pmids"][0] = r["pilot_pmids"][0]
        with self.assertRaises(ValueError):
            select(m,CFG)

    def test_abbreviations(self):
        text = "Dose (0.1 mg/kg, i.p.) in rats was stable. κ ≥ 0.732, p < 0.001.Results: OK."
        s = list(segment(text,0))
        self.assertEqual(len(s),3)
        self.assertIn("in rats",s[0]["text"])
        self.assertEqual([text[x["start"]:x["end"]] for x in s],[x["text"] for x in s])

    def test_pilot(self):
        data = pack([fixture(i) for i in range(10)])
        cfg = dict(CFG,bundle_sha256=sha(data))
        self.assertEqual(len(unpack(data,cfg)),10)
        with self.assertRaises(ValueError):
            unpack(data+b"x",cfg)
        units = read(REF)["units"]
        self.assertEqual(len(units),26)
        self.assertEqual(set(x["pmid"] for x in units),set(read(MANIFEST)["corpus_release"]["pilot_pmids"]))

    def test_no_labels_in_prompt(self):
        text = prompt(fixture(0),CFG)
        self.assertNotIn("DEV:",text)
        self.assertNotIn("pmid",text.lower())
        self.assertIn("[S02]",text)

    def test_template(self):
        nb = read(Path("notebooks/006_task_b.ipynb"))
        normalized = []
        for c in nb["cells"]:
            s = "".join(c["source"])
            if c["cell_type"] == "code":
                compile(s,c["id"],"exec")
                self.assertFalse(c["outputs"])
            if c["id"] == "preflight":
                expected = re.search('BOOTSTRAP_FINGERPRINT = "(.*?)"',s)[1]
            normalized.append(dict(id=c["id"],cell_type=c["cell_type"],
                source="" if c["id"]=="settings" else s.replace(expected,"__BOOTSTRAP_FINGERPRINT__")
                if c["id"]=="preflight" else s))
        self.assertEqual(expected,hashlib.sha256(json.dumps(normalized,sort_keys=True,ensure_ascii=False).encode()).hexdigest())


class Evidence(unittest.TestCase):
    def test_invalid(self):
        for raw in ("{","null",'{"findings":[]}',answer(evidence_sentence_ids=["S11"]),
                    answer(evidence_sentence_ids=["B1:100:S01"]),answer(finding="PMID 1"),
                    answer(finding="Value was 1.24"), answer(pmid=100),
                    answer(numerical_evidence=[dict(sid="S02",literal="2")])):
            self.assertFalse(validate(raw,fixture(0),CFG)["valid"],raw)
        self.assertTrue(validate('{"findings":[]}',fixture(0),CFG)["json_valid"])

    def test_group_and_unit(self):
        v = validate(answer(numerical_evidence=[dict(literal="1.23",sid="S01",group="patients",
                                                    unit="kg",denominator="15")]),fixture(0),CFG)
        self.assertTrue(v["valid"])
        self.assertTrue({"group_review","unit_review","denominator_review","negation_review"}
                        <= set(v["findings"][0]["flags"]))

    def test_isolation_and_review(self):
        d = fixture(0)
        f = validate('{"findings":[{"evidence_sentence_ids":["S02"]}]}',d,CFG,True)["findings"][0]
        self.assertEqual(f["finding"],d["sentences"][1]["text"])
        with self.assertRaises(ValueError):
            resolve(d,["B1:100:S01"])
        k = f["evidence_id"]
        args = ("C01","claim",[k],{k:f},{d["paper_id"]:d})
        with self.assertRaises(ValueError):
            list(claim_rows(*args,namespace="B1"))
        row = next(claim_rows(*args,namespace="DEV"))
        self.assertEqual(row["researcher_decision"],"")
        self.assertIn("mice",row["neighbor_context"])

    def test_omission(self):
        r = scientific_counts({"r":"1"},{},{},set())
        self.assertEqual(r["omitted"],1)
        self.assertIsNone(r["support_rate"])
        with self.assertRaises(ValueError):
            scientific_counts({"r":"1"},{"g":"2"},{"r":"g"},{"g"})


class Operations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.docs = [fixture(i) for i in range(10)]

    def session(self, key="id", prior=0):
        s = Session(self.root,CFG,key,2.73,prior,time.time(),lambda: None)
        s.state["vram"] = 100
        return s

    def test_lock(self):
        with lease(self.root):
            with self.assertRaises(ValueError), lease(self.root,True):
                pass
        p=self.root/"session.lock"
        p.write_text("stale")
        os.utime(p,(1,1))
        with lease(self.root,True) as beat:
            beat()

    def test_incomplete_and_error(self):
        path=self.root/"state.json"
        snapshot(path,dict(a=1))
        (self.root/"state.part").write_text("partial")
        self.assertEqual(restore(path),dict(a=1))
        atomic(path,b'{"data":2,"sha256":"x"}')
        with self.assertRaises(ValueError):
            restore(path)
        with zipfile.ZipFile(share(self.root,self.root)) as z:
            self.assertIn("state.json",z.namelist())

    def test_identity_and_cu(self):
        key=identity(CFG,self.docs,"sha")
        self.assertNotEqual(key,identity(dict(CFG,schema="changed"),self.docs,"sha"))
        self.session(key).finish()
        with self.assertRaises(ValueError):
            self.session("other")
        with self.assertRaises(ValueError):
            self.session(key,34.99)

    def test_unobserved_reservation(self):
        s = self.session()
        self.assertGreater(self.session().base,10)
        s.started -= 14400
        with self.assertRaises(ValueError):
            s.check()

    def test_output_only(self):
        class Tok:
            def decode(self,tokens,**kw):
                return str(tokens)
        rows = decode(Tok(),[[0,9,3,7,0],[9,9,1,2,5]],2,3,[7],["p","q"])
        self.assertEqual(rows[0]["raw"],"[3]")
        self.assertEqual(rows[1]["pmid"],"q")
        self.assertTrue(rows[1]["at_cap"])
        self.assertFalse(rows[1]["eos"])
        with self.assertRaises(ValueError):
            decode(Tok(),[],2,3,[7],["p"])

    def test_resume(self):
        s = self.session()
        calls = []
        def fake(group,cap,fb,retry):
            calls.append((len(group),cap,fb))
            return dict(peak_reserved=30,retry=retry,fallback=fb,rows=[dict(pmid=d["pmid"],valid=fb or d!=self.docs[0]) for d in group])
        first, selected, trials = execute(s,self.docs,CFG,fake)
        self.assertEqual(calls[:3],[(1,512,False),(1,768,False),(1,512,True)])
        self.assertEqual(calls[-3:],[(4,512,False),(4,512,False),(8,512,False)])
        self.assertEqual(selected[0]["mode"],"ids")
        self.assertEqual(len(first),10)
        s.finish()
        execute(self.session(),self.docs,CFG,lambda *a:self.fail("repeated"))
        with self.assertRaises(ValueError):
            execute(s,list(reversed(self.docs)),CFG,fake)

    def test_ids_transport_preserves_strict_denominator(self):
        d = self.docs[0]
        raw = '{"findings":[{"evidence_sentence_ids":["S01","S02"]}]}'
        self.assertTrue(validate(raw,d,CFG,True)["json_valid"])
        for msg in (raw+"```", "```json\n"+raw+"\n```"):
            row = validate(msg,d,CFG,True)
            self.assertTrue(row["valid"])
            self.assertFalse(row["json_valid"])
            self.assertEqual(row["transport_repair"],"markdown_fence")
            self.assertEqual(row["findings"][0]["finding"]," ".join(s["text"] for s in d["sentences"]))
        for bad in (raw+" prose```",raw+raw,raw.replace("S01","S99"),raw.replace("S01","S02"),
                    raw.replace('"S01","S02"','"S02","S01"')):
            self.assertFalse(validate(bad,d,CFG,True)["valid"])

    def test_sentence_grammar(self):
        from src.task_b_inference import sentence_grammar
        class Tokens:
            def encode(self, s, **kwargs):
                return list(map(ord,s))
            def decode(self, ids, **kwargs):
                return "".join(map(chr,ids))
        class Row(list):
            def __getitem__(self,key):
                return Row(super().__getitem__(key))
            def tolist(self):
                return list(self)
        docs = [fixture(0),fixture(1)]
        docs[1]["sentences"].pop()
        allowed = sentence_grammar(Tokens(),docs,3,[0])
        def accepts(index, text):
            for i,t in enumerate(list(map(ord,text))+[0]):
                if t not in allowed(index,Row([0,7,8]+list(map(ord,text[:i])))):
                    return False
            return True
        for groups in ([],[["S01","S02"]],[["S01"],["S02"]],[["S01"],["S02"],["S01","S02"]]):
            raw = json.dumps({"findings":[{"evidence_sentence_ids":g} for g in groups]},separators=(",",":"))
            self.assertTrue(accepts(0,raw))
            self.assertFalse(accepts(0,raw+";"))
            self.assertFalse(accepts(0,raw[:-1]+"-lnd"))
            if groups:
                self.assertFalse(accepts(1,raw))
                self.assertFalse(accepts(0,raw.replace("S02","S99")))
        self.assertFalse(accepts(0,'{"findings":[{"evidence_sentence_ids":["S02","S01"]}]}'))
        self.assertFalse(accepts(0,raw[:-2]+',{"evidence_sentence_ids":["S02"]}]}'))

    def test_ids_only_probes_retry_resume(self):
        calls = []
        def fake(group,cap,fb,retry):
            self.assertTrue(fb)
            calls.append((len(group),cap))
            return dict(peak_reserved=30, retry=retry, fallback=fb,
                        rows=[dict(pmid=d["pmid"],valid=retry or d!=self.docs[0]) for d in group])
        s=self.session()
        first,selected,trials=execute(s,self.docs,CFG,fake,True)
        self.assertEqual(calls,[(1,512),(1,768)]+[(1,512)]*9+[(4,512)]*2+[(8,512)])
        self.assertEqual(sum(r["valid"] for r in first),9)
        self.assertTrue(all(r["valid"] and r["mode"]=="ids" for r in selected))
        s.finish()
        execute(self.session(),self.docs,CFG,lambda *a:self.fail("repeated"),True)

    def test_interrupt(self):
        s=self.session()
        def fake(group,*args):
            if group[0]==self.docs[1]:
                raise OSError("Drive offline")
            return dict(rows=[dict(pmid=group[0]["pmid"],valid=True)])
        with self.assertRaises(OSError):
            execute(s,self.docs,CFG,fake)
        self.assertTrue((self.root/"batch-one-100.json").exists())
        self.assertFalse((self.root/"batch-one-101.json").exists())

    def test_report_and_zip_without_model(self):
        import unittest.mock
        def fake(group, cap, fallback, retry):
            rows = []
            for d in group:
                out = validate(answer(),d,CFG)
                rows.append(dict(pmid=d["pmid"],raw=answer(),eos=True,at_cap=False,
                                 generated_tokens=25,prompt_sha256="example",**out))
            return dict(rows=rows,seconds=5,cap=cap,fallback=fallback,retry=retry,peak_reserved=20)
        s = self.session()
        first,selected,trials = execute(s,self.docs,CFG,fake)
        with unittest.mock.patch("src.task_b_inference.reference_rows",return_value=[{"dummy":1}]):
            report=export(self.root,self.docs,first,selected,trials,False)
        self.assertEqual(report["first_valid"],10)
        self.assertEqual(report["first_eight_seconds"],40)
        self.assertEqual(report["profile"][8]["n"],8)
        self.assertEqual(report["scientific_status"],"pending review")
        self.assertFalse(report["s4"])
        with zipfile.ZipFile(share(self.root,self.root)) as z:
            checks = json.loads(z.read("checksums.json"))
            self.assertEqual(len([k for k in checks if k.startswith("batch-")]),13)
            for k,v in checks.items():
                self.assertEqual(sha(z.read(k)),v)

    def test_probe_oom_does_not_repeat(self):
        s = self.session()
        def fake(group,cap,fb,retry):
            if len(group)>1:
                raise MemoryError()
            return dict(retry=False,fallback=False,peak_reserved=30,
                        rows=[dict(pmid=group[0]["pmid"],valid=True)])
        _,_,trials=execute(s,self.docs,CFG,fake)
        self.assertEqual(trials[-1]["skip"],"GPU OOM")
        self.assertEqual(len(trials),11)
        execute(s,self.docs,CFG,lambda *a:self.fail("repeated"))

    def test_scientific_review_flags(self):
        f=validate(answer(finding="Patients improved",population_or_model="humans"),
                   self.docs[0],CFG)["findings"][0]
        self.assertIn("cross_domain_review",f["flags"])
        self.assertIn("population_or_model_review",f["flags"])

    def test_batch_padding_and_prefix(self):
        from src.task_b_inference import infer
        from types import SimpleNamespace
        from contextlib import nullcontext
        from unittest.mock import MagicMock as Mock, patch
        class Batch(dict):
            def to(self,device):
                return self
        data=Batch()
        data.input_ids=SimpleNamespace(shape=(2,3))
        data.attention_mask=Mock()
        data.attention_mask.sum.return_value.tolist.return_value=[2,3]
        tok=Mock(pad_token_id=0,padding_side="left")
        tok.return_value=data
        tok.apply_chat_template.return_value="test prompt"
        tok.decode.return_value=answer()
        model=Mock()
        model.config.max_position_embeddings=4096
        model.generation_config.eos_token_id=[7]
        output=model.generate.return_value
        output.tolist.return_value=[[0,2,5,9,7],[1,2,5,8,7]]
        torch=Mock()
        torch.inference_mode.return_value=nullcontext()
        torch.equal.return_value=True
        # The mocked generation can finish in one Windows clock tick.
        with (patch.dict("sys.modules", {"torch": torch}),
              patch("src.task_b_inference.time") as clock):
            clock.monotonic.side_effect = [0.0, 1.0, 2.0, 3.0]
            result=infer(model,tok,self.docs[:2],CFG,512,False,False)
            self.assertEqual([r["input_tokens"] for r in result["rows"]],[2,3])
            self.assertFalse(tok.call_args.kwargs["truncation"])
            self.assertTrue(tok.call_args.kwargs["padding"])
            self.assertFalse(model.generate.call_args.kwargs["do_sample"])
            self.assertEqual(model.generate.call_args.kwargs["num_beams"],1)
            torch.equal.return_value=False
            with self.assertRaises(ValueError):
                infer(model,tok,self.docs[:2],CFG,512,False,False)

    def test_supported_gpu_and_preflight(self):
        from src.task_b_inference import gpu_type
        source = "".join(read(Path("notebooks/006_task_b.ipynb"))["cells"][2]["source"])
        guard = source[source.index("    gpu_lines ="):source.index("    print(gpu_lines")]
        from types import SimpleNamespace
        from textwrap import dedent
        for name, size in [("Tesla T4",15), ("NVIDIA L4",22)]:
            self.assertEqual(gpu_type(name, size*1024**3),name.split()[-1])
            exec(dedent(guard),
                 dict(re=re,gpu_probe=SimpleNamespace(stdout="GPU 0: "+name+" (UUID: abc)")))
        for name,size in [("NVIDIA L40",45),("T4",13),("L4",15),("Tesla P100",16)]:
            with self.assertRaises(ValueError):
                gpu_type(name,size*1024**3)

    def test_t4_memory_guard(self):
        session = self.session()
        session.state["device"] = "T4"
        def fake(group,cap,fb,retry):
            return dict(peak_reserved=90 if len(group)==4 else 50, retry=retry, fallback=fb,
                        rows=[dict(pmid=d["pmid"],valid=True) for d in group])
        first, _, trials = execute(session,self.docs,CFG,fake)
        self.assertEqual(len(first),10)
        self.assertEqual(len(trials),11)
        self.assertEqual(trials[-1]["device"],"T4")
        self.assertEqual(len(trials[-1]["rows"]),4)
