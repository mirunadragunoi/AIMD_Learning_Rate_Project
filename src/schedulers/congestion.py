# scheduler de lr inspirat din congestion control ul TCP
# fereastra de congestie adica cwnd inseamna lr
# pachetul pierdut sau timeout inseamna spike in pierdere sau pierdere NaN/inf

# pt TCP emitatorul trimite cat mai multe date cat reteaua face fata
# cand se pierde un pachet adica congestie se reduce brusc cantitatea trimisa si apoi incepe iar sa creasca
# pt cazul nostru cate date trimitem e echivalent cu cat de mare e pasul de invatare

import math


# fac clasa de baza pt congestie si ce au in comun toate variabilele
class SchedulerCongestie:
    # aici pun detectarea congestiei, cooldown ul si limitarea lr ului, comune pt toate

    def __init__(self, optimizer, lr0, lr_min = 1e-5, lr_max = 1.0, thr = 0.15, ema = 0.98, cooldown = 50, warmup = 20):

        # salvez parametrii primiti
        self.opt = optimizer
        self.lr = lr0
        self.lr_min, self.lr_max = lr_min, lr_max
        self.thr, self.ema_factor = thr, ema
        self.cooldown, self.warmup = cooldown, warmup

        # asta e starea interna care se schimba pe parcursul antrenarii
        # ema ul pierderii care e none pana vine primul loss
        self.medie = None              

        # cati pasi s au facut in total
        self.pasi = 0                  

        # cati pasi mai sunt in cooldown
        self.asteptare = 0             

        # retin daca a fost congestie la ultimul pas
        self.ultimul_eveniment = False 

        # scriu lr ul de start in optimizer
        self._seteaza_lr(lr0)

    # detectarea efectiva a congestiei
    def este_congestie(self, pierdere):
        # decid daca pierderea de la pasul curent inseamna congestie

        # pierderea NaN sau inf antrenarea a explodat deci clar congestie
        if math.isnan(pierdere) or math.isinf(pierdere):
            return True                      
        
        # in primii pasi media nu e inca de incredere deci nu detectez nimic
        if self.medie is None or self.pasi < self.warmup:
            return False
        
        # CONGESTIE = pierderea curenta e mult peste media recenta
        return pierdere > self.medie * (1 + self.thr)

    def _actualizeaza_media(self, pierdere):
        # ema este 98% din media veche si 2 din pierderea noua
        # ca sa netezeasca zgomotul dintre batch uri
        if math.isnan(pierdere) or math.isinf(pierdere):
            return             

        # prima pierdere devine media de start
        if self.medie is None:
            self.medie = pierdere               

        else:
            self.medie = self.ema_factor * self.medie + (1 - self.ema_factor) * pierdere

    # interfata comuna apelata din bucla de antrenare
    def on_batch_end(self, loss):
        # apelat dupa fiecare batch
        # parametrul se numeste loss ca in interfata comuna din PLAN.md
        # ca sa mearga si apelul cu nume on_batch_end(loss=...) din train.py

        # tre sa fie nr simplu nu tensor
        # mai departe lucrez cu numele intern pierdere
        pierdere = float(loss)
        congestie = self.este_congestie(pierdere)

        if congestie and self.asteptare == 0:
            # congestie reala deci scadem lr ul si pornesc cooldown ul
            self.lr = self.scade(self.lr)
            self.asteptare = self.cooldown
            self.ultimul_eveniment = True

        else:
            # nu e congestie ori nu suntem in cooldown deci lr ul creste in continuare
            self.lr = self.creste(self.lr)
            self.asteptare = max(self.asteptare - 1, 0)   
            self.ultimul_eveniment = False

        # limitez lr ul ca sa fie intre lr min si lr max
        self.lr = min(max(self.lr, self.lr_min), self.lr_max)
        self._seteaza_lr(self.lr)

        # media o actualizez dupa vf ca spike ul sa fie comparat cu media de dinainte de el
        # altfel spike ul si ar ridica singur pragul
        self._actualizeaza_media(pierdere)
        self.pasi += 1

    def on_epoch_end(self, val_loss):
        # acum nu folosesc semnalul de validare
        pass

    def get_lr(self):
        return self.lr

    def congestion_event(self):
        return self.ultimul_eveniment

    # astea sunt de implementat in subclase

    def creste(self, lr):
        # cum creste lr ul cand nu e congestie
        raise NotImplementedError

    def scade(self, lr):
        # cum scade lr ul cand e congestie
        raise NotImplementedError

    def _seteaza_lr(self, lr):
        # scrie lr ul in optimizer
        for grup in self.opt.param_groups:
            grup["lr"] = lr



class AIMD(SchedulerCongestie):
    # ADDITIVE INCREASE MULTIPLICATIVE DECREASE
    # varianta clasica din TCP

    def __init__(self, optimizer, lr0, alpha = 1e-3, beta = 0.5, **kw):
        self.alpha, self.beta = alpha, beta
        super().__init__(optimizer, lr0, **kw)

    # fara congestie urca incep in linie dreapta
    def creste(self, lr):
        return lr + self.alpha

    # la congestie scade bursc
    def scade(self, lr):
        return lr * self.beta


class MIMD(SchedulerCongestie):
    # MULTIPLICATIVE INCREASE MULTIPLICATIVE DECREASE
    def __init__(self, optimizer, lr0, gamma=1.001, beta=0.5, **kw):
        self.gamma, self.beta = gamma, beta
        super().__init__(optimizer, lr0, **kw)

    # fara congestie urca exponential
    def creste(self, lr):
        return lr * self.gamma

    # la congestie
    def scade(self, lr):
        return lr * self.beta


class AIAD(SchedulerCongestie):
    # ADDITIVE INCREASE ADDITIVE DECREASE 
    def __init__(self, optimizer, lr0, alpha=1e-3, delta=0.05, **kw):
        self.alpha, self.delta = alpha, delta
        super().__init__(optimizer, lr0, **kw)

    # fara congestie
    def creste(self, lr):
        return lr + self.alpha

    # la congestie scade cu o valoare fica
    def scade(self, lr):
        # poate iesi sub lr min
        return lr - self.delta      


class Reno(SchedulerCongestie):
    # SLOW START SI AIMD ca in TCP Reno

    def __init__(self, optimizer, lr0, alpha = 1e-3, beta = 0.5, ss_factor = 1.05, ssthresh = None, tahoe = False, **kw):
        self.alpha, self.beta = alpha, beta
        self.ss_factor = ss_factor

        # varianta mai veche ca e TCP TAHOE
        self.tahoe = tahoe      

        super().__init__(optimizer, lr0, **kw)

        # la inceput pragul e plafonul deci slow strat ul merge pana la prima congestie
        self.ssthresh = ssthresh if ssthresh is not None else self.lr_max

    def creste(self, lr):
        if lr < self.ssthresh:
            # slow start: creștere exponențială, dar fără să sărim peste prag
            return min(lr * self.ss_factor, self.ssthresh)
        # peste prag: creștere aditivă, ca la AIMD
        return lr + self.alpha

    def scade(self, lr):
        # pragul nou = jumătate din LR-ul la care a apărut congestia
        self.ssthresh = max(lr * self.beta, self.lr_min)
        # Reno continuă de la prag; Tahoe o ia de la capăt de jos
        return self.lr_min if self.tahoe else self.ssthresh


class CUBIC(SchedulerCongestie):
    # TCP CUBIC
    # dupa o congestie lr ul revine spre valoarea de dinainte w max dupa o curba cubica

    def __init__(self, optimizer, lr0, beta = 0.7, K = 200, alpha = 1e-3, **kw):
        self.beta, self.K, self.alpha = beta, K, alpha
        super().__init__(optimizer, lr0, **kw)

        # inca nu stiu unde e plafonul real
        self.w_max = None          

        # pasii de la ultima congestie
        self.t = 0                 

    def _actualizeaza_C(self):
        # c e ales ai curba sa porneasca de la beta ori w max si sa ajunga exact la w max dupa k pasi
        self.C = self.w_max * (1 - self.beta) / self.K ** 3

    def creste(self, lr):
        # pana la prima congestie crestere aditiva simpla
        if self.w_max is None:    
            return lr + self.alpha
        
        self.t += 1

        return self.C * (self.t - self.K) ** 3 + self.w_max

    def scade(self, lr):
        # tinem minte lr ul la care a aparut congestia
        self.w_max = lr     

        self._actualizeaza_C()

        # pornesc iar curba de la t egal cu 0
        self.t = 0                 
        return lr * self.beta


# construiesc schedulerul dupa nume
SCHEDULERE = {
    "aimd": AIMD,
    "mimd": MIMD,
    "aiad": AIAD,
    "reno": Reno,
    "cubic": CUBIC,
}


def make_scheduler(name, optimizer, lr0, **kw):
    return SCHEDULERE[name](optimizer, lr0, **kw)