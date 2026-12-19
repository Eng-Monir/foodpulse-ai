import json,os,sys,tempfile,threading,unittest
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server,local_ai
from ml_sentiment import MODEL, TRAIN, TEST, evaluate
class ModelTests(unittest.TestCase):
    def test_training_test_disjoint(self):
        self.assertFalse(set(s for rows in TRAIN.values() for s in rows)&set(s for s,l in TEST))
    def test_predict(self):
        self.assertEqual(MODEL.predict('comida fria e ruim'),'Negativo')
        self.assertEqual(MODEL.predict('xyzzy'),'Indeterminado')
    def test_evaluate(self):
        r=evaluate()
        self.assertEqual(r['correct'],sum(p['expected']==p['predicted'] for p in r['predictions']))
        self.assertEqual(r['test_examples'],len(TEST))
class GenerativeTests(unittest.TestCase):
    def test_unconfigured(self):
        with patch.dict(os.environ,{"FOODPULSE_OLLAMA_MODEL":""}):
            with self.assertRaises(ValueError):local_ai.analyze([])
    def test_evidence_validation(self):
        r=local_ai.validate_output({"resumo":"Problemas","acoes":[{"recomendacao":"Revisar","evidencias":[1,1,True,999]}]},[{"id":1}],"test")
        self.assertEqual(r["actions"][0]["evidence_ids"],[1])
    def test_bad_response(self):
        with self.assertRaises(ValueError):local_ai.validate_output({"resumo":""},[],"test")
    def test_protocol_simulated(self):
        from unittest.mock import MagicMock
        fake=MagicMock()
        fake.open.return_value.__enter__.return_value.read.return_value=json.dumps({"done":True,"message":{"content":json.dumps({"resumo":"Entrega","acoes":[{"recomendacao":"Revisar prazo","evidencias":[2]}]})}}).encode()
        with patch.dict(os.environ,{"FOODPULSE_OLLAMA_MODEL":"test-model"}),patch.object(local_ai,"build_opener",return_value=fake):
            r=local_ai.analyze([{"id":2,"text":"Atraso","rating":1}])
        req=fake.open.call_args.args[0]
        self.assertEqual(req.full_url,"http://127.0.0.1:11434/api/chat")
        self.assertIs(json.loads(req.data)["stream"],False)
        self.assertEqual(r["actions"][0]["evidence_ids"],[2])
class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.old=server.DB;server.DB=Path(self.tmp.name)/'test.sqlite';server.init()
        self.http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
        self.thread=threading.Thread(target=self.http.serve_forever,daemon=True);self.thread.start()
        self.url='http://127.0.0.1:'+str(self.http.server_port)
    def tearDown(self):
        self.http.shutdown();self.http.server_close();self.thread.join();server.DB=self.old;self.tmp.cleanup()
    def call(self,path,body=None,method=None):
        req=Request(self.url+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers={'Content-Type':'application/json'})
        with urlopen(req,timeout=5) as r:return json.load(r)
    def test_dashboard_and_ml(self):
        self.assertEqual(self.call('/api/dashboard')['total'],30)
        self.assertIn('accuracy',self.call('/api/ml/evaluate'))
        self.assertEqual(self.call('/api/ml/predict',{'text':'comida fria e ruim'})['sentiment'],'Negativo')
    def test_invalid_payload(self):
        with self.assertRaises(HTTPError) as e:self.call('/api/ml/predict',{'text':2})
        self.assertEqual(e.exception.code,400)
    def test_unrelated_delete(self):
        with self.assertRaises(HTTPError) as e:self.call('/api/other/1',method='DELETE')
        self.assertEqual(e.exception.code,404)
        self.assertEqual(self.call('/api/dashboard')['total'],30)
    def test_empty_remains_empty(self):
        with server.connect() as c:c.execute('DELETE FROM reviews')
        server.init();self.assertEqual(server.reviews(),[])
    def test_crud_http(self):
        row={'text':'Teste HTTP','rating':4,'channel':'Outro','date':'2026-12-16'}
        self.assertTrue(self.call('/api/reviews',row)['ok'])
        rid=next(r['id'] for r in self.call('/api/dashboard')['reviews'] if r['text']==row['text'])
        row['text']='Mudança HTTP'
        self.assertTrue(self.call('/api/reviews/'+str(rid),row,'PATCH')['ok'])
        self.assertTrue(self.call('/api/reviews/'+str(rid),method='DELETE')['ok'])
        self.assertEqual(self.call('/api/dashboard')['total'],30)
