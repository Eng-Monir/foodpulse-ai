"""Small multinomial naive Bayes text classifier, trained on synthetic examples."""
from collections import Counter
from math import log
import re
from analysis import normal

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
def tokens(text):
    return re.findall(r"[a-z0-9]+", normal(text))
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
    predictions=[{"text":text,"expected":label,"predicted":MODEL.predict(text)} for text,label in TEST]
    correct=sum(p["expected"]==p["predicted"] for p in predictions)
    return {"training_examples":sum(map(len, TRAIN.values())),"test_examples":len(TEST),"correct":correct,"accuracy":round(correct/len(TEST),4),"predictions":predictions,"data":"synthetic"}
if __name__=="__main__":
    import json
    print(json.dumps(evaluate(),ensure_ascii=False,indent=2))
