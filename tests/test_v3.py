import sys,unittest,json,os
from pathlib import Path
from unittest.mock import patch, MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ml_sentiment import MODEL, TRAIN, TEST, evaluate, tokens
from ml_dataset import REGRESSION
import local_ai
class RegressionTests(unittest.TestCase):
    def test_reported_failure(self):
        for text,expected in REGRESSION:
            self.assertEqual(MODEL.predict(text),expected)
    def test_variants(self):
        self.assertEqual(MODEL.predict("Entrega atrasada, comida fria"),"Negativo")
        self.assertEqual(MODEL.predict("Não gostei do atendimento"),"Negativo")
    def test_abstention(self):
        self.assertEqual(MODEL.predict("xyzzy qqqq"),"Indeterminado")
    def test_negation_context(self):
        self.assertIn("neg_gostar",tokens("não gostei"))
        self.assertNotIn("gostar",tokens("não gostei"))
    def test_train_evaluation_separation(self):
        examples={s.casefold().strip() for values in TRAIN.values() for s in values}
        self.assertFalse(examples & {s.casefold().strip() for s,_ in TEST+REGRESSION})
    def test_metric_consistency(self):
        result=evaluate()
        self.assertEqual(sum(sum(row.values()) for row in result["confusion_matrix"].values()),len(TEST))
        self.assertEqual(sum(result["confusion_matrix"][c][c] for c in TRAIN),result["correct"])
        for k,v in result["macro"].items():
            self.assertAlmostEqual(v,sum(c[k] for c in result["per_class"].values())/3,places=4)
class LocalAITests(unittest.TestCase):
    def test_rule_fallback_labelled(self):
        data=[{"id":24,"texto":"A refeição estava fria e o sabor ruim.","nota":1}]
        r=local_ai.validate_output({"resumo":"Comida fria","acoes":[{"recomendacao":"Refeição fria","evidencias":[24,999]}]},data,"test")
        self.assertEqual(r["actions"][0]["source"],"rule")
        self.assertEqual(r["actions"][0]["evidence_ids"],[24])
        self.assertTrue(r["actions"][0]["recommendation"].startswith("Revisar"))
    def test_keep_valid_generated(self):
        r=local_ai.validate_output({"resumo":"Atraso","acoes":[{"recomendacao":"Monitorar prazos","evidencias":[1]}]},[{"id":1}],"test")
        self.assertEqual(r["actions"][0]["source"],"ollama")
    def test_no_action_from_positive_rule(self):
        r=local_ai.validate_output({"resumo":"Positivo","acoes":[{"recomendacao":"Experiência ótima","evidencias":[26]}]},[{"id":26,"texto":"Muito bom","nota":5}],"test")
        self.assertEqual(r["actions"],[])
    def test_timeout_specific(self):
        fake=MagicMock();fake.open.side_effect=TimeoutError()
        with patch.dict(os.environ,{"FOODPULSE_OLLAMA_MODEL":"qwen2.5:0.5b"}),patch.object(local_ai,"build_opener",return_value=fake):
            with self.assertRaisesRegex(ValueError,"300 segundos"):
                local_ai.analyze([{"id":1,"text":"Atrasou","rating":1}])
            self.assertEqual(fake.open.call_args.kwargs["timeout"],300)
    def test_request_cap(self):
        fake=MagicMock()
        fake.open.return_value.__enter__.return_value.read.return_value=json.dumps({"done":True,"message":{"content":json.dumps({"resumo":"ok","acoes":[]})}}).encode()
        with patch.dict(os.environ,{"FOODPULSE_OLLAMA_MODEL":"qwen2.5:0.5b"}),patch.object(local_ai,"build_opener",return_value=fake):
            r=local_ai.analyze([{"id":i,"text":"x"*400,"rating":1} for i in range(10)])
        req=json.loads(fake.open.call_args.args[0].data)
        self.assertEqual(r["count"],5)
        self.assertEqual(req["options"]["num_ctx"],2048)
        self.assertEqual(len(json.loads(req["messages"][1]["content"])[0]["texto"]),250)
