# fac niste teste pt schedulere pe niste pierderi cum ar fi false ca nu fac antrenare reala
# nu antrenez nicio retea si ii dau schedulerului direct o lista de pierderi inventate ca sa vf ca lr ul se schimba asa cum spunme teoria
# asa stiu daca schedulerele fac ce trebuie inainte sa le folosim pe cifar

import os
import random
import sys
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.schedulers.congestion import AIMD, MIMD, AIAD, Reno, CUBIC, parametri_pe_pas


def construieste_optimizer(lr=0.01):
    # am nevoie de optimizer in care sa scrie lr ul pt schedulers
    # fac un optimizer SGD pt un singur parametru fals adica tensor cu un 0 za sa nu construiesc o retea intreaga

    p = torch.nn.Parameter(torch.zeros(1))
    return torch.optim.SGD([p], lr=lr)

def feed(scheduler, pierderi):
    # ii dau schedulerului o lista de pierderi exact cum ar face bucla de antrenare dupa fiecare batch
    # retin in evenimente si daca a fost congestie sau nu

    lrs, evenimente = [], []

    for pierdere in pierderi:
        scheduler.on_batch_end(pierdere)
        lrs.append(scheduler.get_lr())
        evenimente.append(scheduler.congestion_event())

    return lrs, evenimente

# TESTELE!!!!!!!!!

def test_aimd_creste_aditiv_fara_congestie():
    # fara congestie aimd trebuie doar sa adune alpha la fiecare pas
    s = AIMD(construieste_optimizer(), lr0 = 0.01, alpha = 0.001, lr_max = 1.0)

    # am 10 pasi cu pierdere constanta deci nicio congestie
    lrs, evenimente = feed(s, [1.0] * 10)

    # niciun pas nu trebuie marcat ca congestie
    assert not any(evenimente)

    # dupa 10 pasi ar fi 0.02 si compar cu o toleranta mica
    assert abs(lrs[-1] - (0.01 + 10 * 0.001)) < 1e-9


def test_aimd_un_spike_injumatateste_lr_o_data():
    # un singur spike in pierdere trebuie sa injumatateasca lr ul adica beta = 0.5
    s = AIMD(construieste_optimizer(), lr0 = 0.01, alpha = 0.001, beta = 0.5, cooldown = 50)

    # fac 100 de pasi ca sa treaca warm up ul si EMA ul sa ajunga la 1.0 
    feed(s, [1.0] * 100)

    # lr ul inainte de spike                      
    lr_inainte = s.get_lr() 

    # aici am congestie
    s.on_batch_end(5.0)    
                       
    assert s.congestion_event()
    assert abs(s.get_lr() - lr_inainte * 0.5) < 1e-9


def test_cooldown_ignora_al_doilea_spike():
    # dupa o scadere urmatoarele spike uri din perioada de cooldown sunt ignorate
    # altfel cateva batch uri proasta la rand ar taia lr ul
    s = AIMD(construieste_optimizer(), lr0 = 0.01, cooldown = 50)

    feed(s, [1.0] * 100)

    # spike urile repetate in cooldown
    _, evenimente = feed(s, [5.0, 1.0, 5.0, 5.0])  

    # aici conteaza doar primul spike
    assert sum(evenimente) == 1 


def test_nan_este_congestie():
    # o pierdere NaN inseamna ca antrenarea a expodat deci trebuie tratata ca congestie
    s = AIMD(construieste_optimizer(), lr0 = 0.1)

    # trebuie tratata congestia si in warmup
    s.on_batch_end(float("nan")) 

    assert s.congestion_event()

    assert abs(s.get_lr() - 0.05) < 1e-9


def test_nan_in_cooldown_scade_iar():
    # un NaN e ca un timeout in TCP deci trebuie sa scada lr ul chiar daca suntem in cooldown
    # altfel daca antrenarea explodeaza imediat dupa un spike lr ul ar continua sa creasca
    s = AIMD(construieste_optimizer(), lr0 = 0.01, alpha = 0.001, beta = 0.5, cooldown = 50)

    # 100 de pasi ca sa treaca warmup ul si EMA ul sa ajunga la 1.0
    feed(s, [1.0] * 100)

    # spike normal deci prima scadere si porneste cooldown ul de 50 de pasi
    s.on_batch_end(5.0)
    lr_dupa_spike = s.get_lr()

    # NaN la pasul urmator adica in plin cooldown
    s.on_batch_end(float("nan"))

    # trebuie sa fie congestie si lr ul injumatatit a doua oara
    assert s.congestion_event()
    assert abs(s.get_lr() - lr_dupa_spike * 0.5) < 1e-9

    # si cooldown ul a repornit de la capat adica 50 de pasi
    assert s.asteptare == 50


def test_fara_detectie_in_warmup():
    # in primii warmip pasi EMA ul nu e inca stabil pt ca are prea putine valori deci n am cum sa detectez congestii nici daca pierderea sare
    s = AIMD(construieste_optimizer(), lr0 = 0.01, warmup = 20)

    # am salturi mari dar suntem in primii 4 pasi
    _, evenimente = feed(s, [1.0, 10.0, 1.0, 10.0])   

    assert not any(evenimente)


def test_lr_ramane_intre_limite():
    # pt toate schedulerele lr ul nu iese niciodata din lr min si lr max oricate congestii ar fi

    # iau fiecare clasa pe rand
    for clasa in [AIMD, MIMD, AIAD, Reno, CUBIC]:   
        # cooldown ul 0 inseamna ca fiecare spike produce o scadere 
        s = clasa(construieste_optimizer(), lr0 = 0.01, lr_min = 1e-4, lr_max = 0.1, cooldown = 0)

        # 2000 de pași liniștiți (LR-ul urcă spre plafon),
        # apoi 200 de perechi "spike, normal" (LR-ul e împins spre podea)

        # iau 2000 de pasi ca lr ul sa urce spre plafon
        pierderi = [1.0] * 2000 + [100.0, 1.0] * 200   

        # 200 de perechi spike normal ca sa impic lr ul in jos
        lrs, _ = feed(s, pierderi)

        assert all(1e-4 <= lr <= 0.1 + 1e-12 for lr in lrs), clasa.__name__


def test_lr_ajunge_in_optimizer():
    # pt ca nu e suficient ca schedulerul sa si calculeze lr ul intern trebuie sa si scrie in optimizer
    # altfel antrenarea o sa foloseasca tot lr ul vechi

    optimizer = construieste_optimizer()
    s = AIMD(optimizer, lr0 = 0.02, alpha = 0.01)

    # un pas fara congestie
    s.on_batch_end(1.0) 

    # aici citesc lr ul direct din optimizer                      
    assert abs(optimizer.param_groups[0]["lr"] - 0.03) < 1e-9   


def test_reno_slow_start_apoi_aditiv():
    # pt RENO sub ssthresh lr ul creste exponential adica slow start
    # iar peste ssthresh creste aditiv ca la AIMD

    s = Reno(construieste_optimizer(), lr0 = 0.01, alpha = 0.001, ss_factor = 2.0, ssthresh = 0.05)

    lrs, _ = feed(s, [1.0] * 5)

    assert [round(x, 6) for x in lrs] == [0.02, 0.04, 0.05, 0.051, 0.052]


def test_cubic_revine_la_wmax_dupa_K_pasi():
    # pt CUBIC dupa o congestie lr ul scade la beta * w max si apoi dupa exact k pasi trebuie sa revina la w max
    # adica lr ul inainte de congestie

    s = CUBIC(construieste_optimizer(), lr0 = 0.05, beta = 0.7, K = 100, cooldown = 0, warmup = 0)

    # 2 pasi normali ca EMA ul sa aiba val
    s.on_batch_end(1.0)                       
    s.on_batch_end(1.0)

    # acesta va fi w_max
    w = s.get_lr()                            

    # CONGESTIE!
    s.on_batch_end(100.0)                     

    # daca a scazut la beta * w max
    assert abs(s.get_lr() - 0.7 * w) < 1e-9   

    # opresc detectarea ca sa urmaresc doar curba
    s.thr = 1e9                               

    # sa am exact 100 de pasi
    feed(s, [1.0] * 100)                      

    # am revenit la w max
    assert abs(s.get_lr() - w) < 1e-6


def test_parametri_pe_pas_converteste_corect():
    # valorile pe epoca trebuie sa devina valori pe pas
    # altfel acelasi config ar da lr uri complet diferite pe digits si pe cifar

    # 352 de pasi pe epoca adica cifar cu batch 128
    p = parametri_pe_pas({"alpha_epoca": 0.1, "cooldown_epoca": 0.5, "warmup_epoca": 0.1, "K_epoca": 2.0}, 352)

    # 0.1 / 352 = ~2.84e-4 pe pas
    assert abs(p["alpha"] - 0.1 / 352) < 1e-12

    # 0.5 * 352 = 176 de pasi
    assert p["cooldown"] == 176

    # 0.1 * 352 = 35.2 deci rotunjit 35
    assert p["warmup"] == 35

    # 2.0 * 352 = 704 de pasi
    assert p["K"] == 704

    # cheile _epoca nu mai trebuie sa ramana in rezultat ca altfel crapa constructorul
    assert not any(cheie.endswith("_epoca") for cheie in p)


def test_parametri_pe_pas_restul_neschimbat():
    # cheile fara _epoca trec asa cum sunt si dictionarul primit nu se modifica
    # conteaza pt ca acelasi config e folosit pt mai multe rulari

    config = {"alpha_epoca": 0.09, "beta": 0.5, "thr": 0.15, "lr_max": 0.3}
    copie = dict(config)

    p = parametri_pe_pas(config, 45)

    # 0.09 / 45 = 0.002 adica exact alpha ul folosit acum pe digits
    assert abs(p["alpha"] - 0.002) < 1e-12
    assert abs(p["beta"] - 0.5) < 1e-12
    assert abs(p["thr"] - 0.15) < 1e-12
    assert abs(p["lr_max"] - 0.3) < 1e-12

    # config ul original a ramas neatins
    assert config == copie


def test_parametri_pe_pas_minim_un_pas():
    # pe un set foarte mic o durata scurta ar iesi 0 pasi si ar disparea de tot
    # de ex cooldown_epoca = 0.01 cu 10 pasi da 0.1 adica 0 rotunjit deci trebuie sa iasa 1
    p = parametri_pe_pas({"cooldown_epoca": 0.01}, 10)

    assert p["cooldown"] == 1

    # si rezultatul merge direct in constructor
    s = AIMD(construieste_optimizer(), lr0 = 0.01, **parametri_pe_pas({"alpha_epoca": 0.09, "cooldown_epoca": 1.0}, 45))

    # 0.09 / 45 = 0.002 si 1.0 * 45 = 45 de pasi
    assert abs(s.alpha - 0.002) < 1e-12
    assert s.cooldown == 45


def test_zscore_putine_alarme_pe_zgomot():
    # pe un loss care e doar zgomot gaussian detectorul zscore cu k = 3 trebuie sa dea foarte putine alarme
    # asta e tot rostul lui: pragul se adapteaza la cat de zgomotos e loss ul
    # pt o gaussiana peste 3 sigma sunt ~0.13% din valori, deci la 2000 de pasi ~3 alarme
    s = AIMD(construieste_optimizer(), lr0 = 0.01, detector = "zscore", k = 3.0, cooldown = 0)

    # zgomot gaussian cu medie 1.0 si sigma 0.05, cu seed fix ca sa fie acelasi la fiecare rulare
    generator = random.Random(0)
    _, evenimente = feed(s, [generator.gauss(1.0, 0.05) for _ in range(2000)])

    # las o marja: cel mult 1% adica 20 de alarme din 2000
    assert sum(evenimente) <= 20


def test_zscore_spike_de_10_sigma_da_alarma():
    # un spike de 10 sigma peste medie nu poate fi zgomot deci trebuie sa fie congestie
    s = AIMD(construieste_optimizer(), lr0 = 0.01, detector = "zscore", k = 3.0, cooldown = 0)

    # 500 de pasi de zgomot (medie 1.0, sigma 0.05) ca EMA ul si varianta sa se stabilizeze
    generator = random.Random(0)
    feed(s, [generator.gauss(1.0, 0.05) for _ in range(500)])

    # 1.0 + 10 * 0.05 = 1.5
    s.on_batch_end(1.5)

    assert s.congestion_event()


def test_confirmari_un_singur_spike_nu_ajunge():
    # cu confirmari = 3 un singur batch prost nu trebuie sa scada lr ul, ca la cele 3 ACK uri duplicate din TCP Reno
    s = AIMD(construieste_optimizer(), lr0 = 0.01, confirmari = 3, cooldown = 0)

    feed(s, [1.0] * 100)

    # un spike izolat apoi un pas normal care reseteaza contorul
    _, evenimente = feed(s, [5.0, 1.0])
    assert not any(evenimente)

    # trei spike uri la rand: abia al treilea e congestie
    _, evenimente = feed(s, [5.0, 5.0, 5.0])
    assert evenimente == [False, False, True]


def test_confirmari_nan_ramane_imediat():
    # un NaN e explozie deci trebuie sa scada lr ul imediat, fara sa astepte confirmari si chiar in cooldown
    s = AIMD(construieste_optimizer(), lr0 = 0.01, alpha = 0.001, beta = 0.5, confirmari = 3, cooldown = 50)

    feed(s, [1.0] * 100)

    # trei spike uri la rand pornesc cooldown ul
    feed(s, [5.0, 5.0, 5.0])
    lr_inainte = s.get_lr()

    # NaN la pasul urmator, in cooldown si fara alte depasiri inainte
    s.on_batch_end(float("nan"))

    assert s.congestion_event()
    assert abs(s.get_lr() - lr_inainte * 0.5) < 1e-9


if __name__ == "__main__":
    teste = [v for k, v in list(globals().items()) if k.startswith("test_")]
    for test in teste:
        test()
        print("ok ", test.__name__)
    print(f"{len(teste)} teste trecute")      