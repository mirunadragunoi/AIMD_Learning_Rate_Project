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

    def __init__(self, optimizer, lr0, lr_min = 1e-5, lr_max = 1.0, thr = 0.15, ema = 0.98, cooldown = 50, warmup = 20, detector = "relativ", k = 3.0, confirmari = 1):

        # salvez parametrii primiti
        self.opt = optimizer
        self.lr = lr0
        self.lr_min, self.lr_max = lr_min, lr_max
        self.thr, self.ema_factor = thr, ema
        self.cooldown, self.warmup = cooldown, warmup

        # detectorul v2 (dupa B5): parametri noi, optionali
        # cu valorile implicite comportamentul e exact cel de dinainte (detectorul v1 relativ, o singura depasire)
        # detector = "relativ": congestie daca pierdere > medie * (1 + thr), ca in v1
        # detector = "zscore":  congestie daca pierdere > medie + k * sigma, adica pragul se adapteaza la zgomot
        #   de ex medie 0.40 si sigma 0.07 cu k = 3 dau pragul 0.40 + 3 * 0.07 = 0.61
        #   pe un set zgomotos sigma e mare si pragul urca singur, pe unul linistit sigma e mic si pragul coboara
        if detector not in ("relativ", "zscore"):
            raise ValueError(f"detector trebuie sa fie relativ sau zscore, nu {detector}")
        self.detector, self.k = detector, k

        # confirmari = cate depasiri CONSECUTIVE trebuie ca sa declar congestie
        # analogia: in TCP Reno emitatorul nu reactioneaza la primul ACK duplicat ci abia la al 3 lea (fast retransmit)
        # pt ca un singur ACK duplicat poate veni doar din pachete reordonate, nu dintr o pierdere (de verificat in surse)
        # la noi un singur batch prost poate fi doar zgomot, 2 sau 3 la rand e mai probabil sa fie o problema reala
        self.confirmari = confirmari

        # asta e starea interna care se schimba pe parcursul antrenarii
        # ema ul pierderii care e none pana vine primul loss
        self.medie = None

        # varianta loss ului urmarita tot cu EMA, cu acelasi factor ema, pt detectorul zscore
        # pornesc de la 0 si numar actualizarile ca sa pot corecta bias ul de la inceput
        self.varianta = 0.0
        self.actualizari = 0

        # cate depasiri am avut la rand pana acum
        self.depasiri = 0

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
        
        if self.detector == "zscore":
            # CONGESTIE = pierderea curenta e cu mai mult de k deviatii standard peste media recenta
            return pierdere > self.medie + self.k * math.sqrt(self._varianta_corectata())

        # CONGESTIE = pierderea curenta e mult peste media recenta
        return pierdere > self.medie * (1 + self.thr)

    def _varianta_corectata(self):
        # varianta porneste de la 0 deci la primii pasi e mult prea mica
        # o impart la 1 - ema ** nr de actualizari, ca la corectia de bias din lr_range_test
        # de ex dupa 20 de pasi cu ema 0.98: 1 - 0.98 ** 20 = ~0.33 deci varianta reala e de ~3 ori mai mare
        if self.actualizari == 0:
            return 0.0
        return self.varianta / (1 - self.ema_factor ** self.actualizari)

    def _actualizeaza_media(self, pierdere):
        # ema este 98% din media veche si 2 din pierderea noua
        # ca sa netezeasca zgomotul dintre batch uri
        if math.isnan(pierdere) or math.isinf(pierdere):
            return

        # prima pierdere devine media de start
        if self.medie is None:
            self.medie = pierdere

        else:
            # diferenta fata de media VECHE, inainte s o actualizez
            diferenta = pierdere - self.medie

            self.medie = self.ema_factor * self.medie + (1 - self.ema_factor) * pierdere

            # varianta cu EMA: cat de departe sunt loss urile de medie, netezit cu acelasi factor
            # formula incrementala pt varianta ponderata exponential: v = ema * (v + (1 - ema) * diferenta ** 2)
            # de ex ema 0.98, v = 0.004 si diferenta 0.1: 0.98 * (0.004 + 0.02 * 0.01) = 0.98 * 0.0042 = ~0.0041
            self.varianta = self.ema_factor * (self.varianta + (1 - self.ema_factor) * diferenta ** 2)
            self.actualizari += 1

    # interfata comuna apelata din bucla de antrenare
    def on_batch_end(self, loss):
        # apelat dupa fiecare batch
        # parametrul se numeste loss ca in interfata comuna din PLAN.md
        # ca sa mearga si apelul cu nume on_batch_end(loss=...) din train.py

        # tre sa fie nr simplu nu tensor
        # mai departe lucrez cu numele intern pierdere
        pierdere = float(loss)
        depasire = self.este_congestie(pierdere)

        # numar depasirile consecutive: la primul pas fara depasire contorul revine la 0
        if depasire:
            self.depasiri += 1
        else:
            self.depasiri = 0

        # congestie doar dupa confirmari depasiri la rand
        # cu confirmari = 1 (implicit) orice depasire e congestie, exact ca in v1
        congestie = self.depasiri >= self.confirmari

        # NaN sau inf e ca un timeout in TCP adica nu s a pierdut doar un pachet ci nu mai vine nimic inapoi
        # in TCP timeout ul e tratat mai dur decat o pierdere obisnuita deci aici trece si peste cooldown
        # altfel un NaN venit in cooldown ar fi ignorat si lr ul ar creste chiar cand antrenarea explodeaza
        # trece si peste confirmari: la explozie nu are sens sa mai astept inca 2 pasi
        explozie = math.isnan(pierdere) or math.isinf(pierdere)

        if explozie or (congestie and self.asteptare == 0):
            # congestie reala sau explozie deci scadem lr ul si pornesc cooldown ul
            # la explozie cooldown ul reporneste de la capat chiar daca eram deja in el
            self.lr = self.scade(self.lr)
            self.asteptare = self.cooldown
            self.ultimul_eveniment = True

            # dupa o scadere incep sa numar depasirile de la 0
            self.depasiri = 0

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


# transformarea parametrilor din unitati pe epoca in unitati pe pas

# problema e ca alpha cooldown K si warmup sunt numarati in pasi
# pe digits am ~45 de pasi pe epoca iar pe cifar cu batch 128 am ~352 adica 45000 / 128
# deci acelasi alpha = 2e-3 pe pas ar urca lr ul pe cifar de ~8 ori mai repede pe epoca
# daca in config scriu valorile pe epoca le pot folosi pe orice set de date

# cheile care se impart la nr de pasi adica cresterea pe epoca se imparte pe toti pasii epocii
CHEI_IMPARTITE = {"alpha_epoca": "alpha"}

# cheile care se inmultesc cu nr de pasi adica o durata in epoci devine o durata in pasi
CHEI_INMULTITE = {"cooldown_epoca": "cooldown", "warmup_epoca": "warmup", "K_epoca": "K"}


def parametri_pe_pas(params, pasi_pe_epoca):
    # primeste de ex {"alpha_epoca": 0.1, "cooldown_epoca": 0.5, "beta": 0.5} si pasi_pe_epoca = 352
    # si intoarce {"alpha": 0.1 / 352, "cooldown": 176, "beta": 0.5}
    # se apeleaza in train.py inainte de make_scheduler cand stiu deja len(train_loader)

    if pasi_pe_epoca <= 0:
        raise ValueError(f"pasi_pe_epoca trebuie sa fie pozitiv, nu {pasi_pe_epoca}")

    # fac un dictionar nou ca sa nu stric config ul primit
    # altfel daca acelasi config e folosit pt mai multe rulari a doua oara n ar mai gasi cheile _epoca
    rezultat = {}

    for cheie, valoare in params.items():
        if cheie in CHEI_IMPARTITE:
            # de ex alpha_epoca = 0.1 cu 352 de pasi deci alpha = 0.1 / 352 = ~2.8e-4 pe pas
            rezultat[CHEI_IMPARTITE[cheie]] = valoare / pasi_pe_epoca

        elif cheie in CHEI_INMULTITE:
            # de ex cooldown_epoca = 0.5 cu 352 de pasi deci cooldown = round(176.0) = 176 de pasi
            # minim 1 ca sa nu dispara de tot pe seturi foarte mici
            rezultat[CHEI_INMULTITE[cheie]] = max(1, round(valoare * pasi_pe_epoca))

        elif cheie.endswith("_epoca"):
            # o cheie _epoca pe care nu o stiu e probabil o greseala de scriere in config
            # mai bine opresc aici decat sa ajunga la constructor si sa crape mai incolo cu alt mesaj
            raise ValueError(f"nu stiu sa convertesc cheia {cheie}")

        else:
            # restul trec neschimbati de ex beta thr ema lr_max
            rezultat[cheie] = valoare

    # daca am si alpha si alpha_epoca in acelasi config nu stiu pe care sa l aleg
    for cheie_epoca, cheie_pas in {**CHEI_IMPARTITE, **CHEI_INMULTITE}.items():
        if cheie_epoca in params and cheie_pas in params:
            raise ValueError(f"am si {cheie_epoca} si {cheie_pas} in config, las doar una")

    return rezultat