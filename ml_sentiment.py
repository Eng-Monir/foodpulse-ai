"""Small multinomial naive Bayes text classifier, trained on synthetic examples."""
from collections import Counter
from math import log
import re
from analysis import normal
from ml_dataset import EXTRA, HOLDOUT, REGRESSION

# Synthetic, manually selected examples. This is not representative market data.
TRAIN = {
 "Positivo": ["comida deliciosa e atendimento gentil","entrega rápida chegou cedo","adorei a refeição","embalagem perfeita e bem fechada","ótimo sabor e preço justo","recomendo o restaurante","pedido excelente tudo correto","aplicativo fácil de usar","porção boa e ingredientes frescos","equipe simpática resolveu o problema","gostei muito do prato","motoboy educado e pontual"],
 "Negativo": ["comida fria e ruim","entrega atrasou muito","embalagem vazou molho","pedido cancelado sem aviso","atendimento grosseiro e lento","preço caro demais","faltou item na sacola","aplicativo travou no pagamento","sabor péssimo","demorou horas para chegar","cupom não funcionou","suporte ignorou a reclamação"],
 "Neutro": ["pedido recebido às oito","comprei dois pratos","entrega feita no endereço indicado","embalagem de papel","paguei usando cartão","o restaurante abriu hoje","menu tem três opções","solicitei uma porção","pedido para retirada","a taxa consta no recibo","recebi a nota fiscal","escolhi o prato do dia"]
}
TEST = [
 ("gostei do sabor delicioso","Positivo"),("atendimento gentil e rápido","Positivo"),("recomendo a refeição excelente","Positivo"),("ingredientes frescos e preço justo","Positivo"),
 ("pedido atrasou e ficou frio","Negativo"),("embalagem vazou durante a entrega","Negativo"),("aplicativo travou de novo","Negativo"),("atendimento lento e grosseiro","Negativo"),
 ("paguei com cartão no pedido","Neutro"),("escolhi duas opções do menu","Neutro"),("recebi o pedido às nove","Neutro"),("solicitei retirada no endereço indicado","Neutro")]
TRAIN = {label: examples + EXTRA[label] for label, examples in TRAIN.items()}
TEST = TEST + HOLDOUT
# Domain-specific normalization, not a general Portuguese stemmer.
ALIASES = {
    "fria":"frio","frias":"frio","frios":"frio","gelada":"gelado","gelados":"gelado",
    "atrasada":"atraso","atrasado":"atraso","atrasou":"atraso","atrasos":"atraso",
    "demorou":"demora","demorada":"demora","demorado":"demora",
    "deliciosa":"delicioso","deliciosas":"delicioso","gostosa":"gostoso","gostosos":"gostoso",
    "quentinho":"quente","quentinha":"quente","rapida":"rapido","rapidinho":"rapido",
    "educada":"educado","gentis":"gentil","ruins":"ruim","otima":"otimo",
    "boa":"bom","boas":"bom","gostei":"gostar","gostamos":"gostar",
    "funcionou":"funcionar","funciona":"funcionar","funcionava":"funcionar",
    "travou":"travar","travando":"travar","chegou":"chegar","chegaram":"chegar",
    "horrivel":"pessimo","pessima":"pessimo","reclamacoes":"reclamacao",
    "pratos":"prato","pedidos":"pedido","porcoes":"porcao","taxas":"taxa",
}
STOP = set("a o as os um uma uns umas de do da dos das e em no na nos nas por para com ao aos que se foi estava estavao muito muita mais menos meu minha seu sua eu ele ela eles elas isso esse essa esse mesmo ja tambem ate bem".split())
BREAKS = {"mas","porem","contudo","entretanto","todavia"}
NEGATORS = {"nao","nunca","sem","nada","ninguem"}
def tokens(text):
    # Keep a short negation scope, reset at punctuation and contrast.
    result=[]; remaining=0; previous=None
    for raw in re.findall(r"[a-z0-9]+|[.!?,;:]", normal(text)):
        if raw in BREAKS or raw in ".!?,;:":
            remaining=0; previous=None
            if raw in BREAKS: result.append("contraste")
            continue
        if raw in NEGATORS:
            remaining=2
            result.append("negacao")
            previous=None
            continue
        if raw in STOP: continue
        word=ALIASES.get(raw,raw)
        if remaining:
            word="neg_"+word
            remaining-=1
        result.append(word)
        if previous: result.append(previous+"__"+word)
        previous=word
    return result
class NaiveBayes:
    def __init__(self, train=TRAIN, alpha=1.0):
        self.counts={label:Counter(t for s in examples for t in tokens(s)) for label,examples in train.items()}
        self.vocab=set().union(*(set(c) for c in self.counts.values()))
        self.totals={label:sum(c.values()) for label,c in self.counts.items()}
        self.priors={label:log(len(samples)/sum(map(len,train.values()))) for label,samples in train.items()}
        self.alpha=alpha
    def predict(self,text):
        words=[t for t in tokens(text) if t in self.vocab]
        if not words:
            return "Indeterminado"
        scores={label:self.priors[label]+sum(log((c[t]+self.alpha)/(self.totals[label]+self.alpha*len(self.vocab))) for t in words) for label,c in self.counts.items()}
        best=max(scores,key=scores.get)
        if list(scores.values()).count(scores[best])>1:
            return "Indeterminado"
        return best
MODEL=NaiveBayes()
def evaluate():
    labels=list(TRAIN)
    predictions=[{"text":text,"expected":label,"predicted":MODEL.predict(text)} for text,label in TEST]
    correct=sum(p["expected"]==p["predicted"] for p in predictions)
    matrix={label:{out:0 for out in labels+["Indeterminado"]} for label in labels}
    for p in predictions: matrix[p["expected"]][p["predicted"]]+=1
    per_class={}
    for label in labels:
        tp=matrix[label][label]
        predicted=sum(row[label] for row in matrix.values())
        actual=sum(matrix[label].values())
        precision=tp/predicted if predicted else 0
        recall=tp/actual if actual else 0
        f1=2*precision*recall/(precision+recall) if precision+recall else 0
        per_class[label]={"precision":precision,"recall":recall,"f1":f1,"support":actual}
    macro={k:round(sum(row[k] for row in per_class.values())/len(labels),4) for k in ("precision","recall","f1")}
    regressions=[{"text":text,"expected":label,"predicted":MODEL.predict(text)} for text,label in REGRESSION]
    return {"training_examples":sum(map(len, TRAIN.values())),"test_examples":len(TEST),"correct":correct,
            "accuracy":round(correct/len(TEST),4),"macro":macro,"per_class":per_class,
            "confusion_matrix":matrix,"predictions":predictions,"regressions":regressions,"data":"synthetic"}
if __name__=="__main__":
    import json
    print(json.dumps(evaluate(),ensure_ascii=False,indent=2))
