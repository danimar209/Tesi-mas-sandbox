# Catalogo delle 21 istanze e relative soluzioni

Questo file descrive in modo ordinato il carico sperimentale usato dalla tesi.
I due progetti eseguono le stesse 21 istanze: 7 famiglie di problemi, 3 varianti per famiglia.

Ogni istanza viene risolta tramite una catena di task multi-agent. Nel progetto Kafka i task sono
instradati tramite topic Kafka e agenti long-running; nel progetto Sandbox gli stessi task vengono
eseguiti in ambienti isolati. La logica funzionale e volutamente deterministica, cosi i risultati
sono ripetibili e confrontabili.

## Vista sintetica

| ID | Famiglia | Varianti | Obiettivo |
|---|---|---:|---|
| P1 | Travel Concierge | 3 | Organizzare viaggio, piano operativo e prenotazione simulata |
| P2 | Auto Insurance Agent | 3 | Gestire membership, sinistro, assistenza e reward |
| P3 | Incident Management | 3 | Aprire, aggiornare e chiudere un incident IT |
| P4 | Academic Research | 3 | Analizzare un tema scientifico e sintetizzare evidenze |
| P5 | Order Processing | 3 | Validare ordine, pagamento, fulfillment e consegna |
| P6 | Financial Advisor | 3 | Costruire una proposta di investimento coerente con il rischio |
| P7 | Customer Service | 3 | Gestire ticket cliente e piano di risoluzione |

---

## P1 - Travel Concierge

Il problema richiede di costruire un piano di viaggio completo: raccolta preferenze, proposta
itinerario, supporto pre-partenza, prenotazione simulata e sintesi finale.

### P1_TRAVEL__V1 - Barcellona, coppia, budget medio

**Richiesta.** Organizzare 3 giorni a Barcellona per 2 adulti, partenza da Milano a maggio,
con budget medio e preferenze per cibo locale e musei.

**Scopo.** Comporre un itinerario breve ma bilanciato tra cultura, quartieri cittadini e ristorazione.

**Risoluzione attesa.** Il sistema propone un piano di 3 giorni, seleziona attivita coerenti con
musei e cucina locale, produce una checklist pre-partenza, simula una prenotazione con costo
stimato e chiude con una sintesi operativa per l'utente.

### P1_TRAVEL__V2 - Tokyo, solo traveler, budget alto

**Richiesta.** Organizzare 5 giorni a Tokyo per 1 adulto, partenza da Roma a ottobre, budget alto,
con interesse per tecnologia, templi e trasporti efficienti.

**Scopo.** Preparare un viaggio piu ricco, con attenzione a spostamenti, quartieri tecnologici e
visite culturali.

**Risoluzione attesa.** Il sistema costruisce un itinerario a piu tappe, include opzioni premium,
prevede indicazioni sui trasporti, genera checklist di viaggio e simula booking/pagamento con
output finale consolidato.

### P1_TRAVEL__V3 - Lisbona, famiglia, budget contenuto

**Richiesta.** Organizzare 4 giorni a Lisbona per 2 adulti e 2 bambini, partenza da Napoli a giugno,
budget contenuto, con preferenze per spiaggia, quartieri storici e attivita family-friendly.

**Scopo.** Trovare un compromesso tra costi, tempi, sicurezza e attivita adatte ai bambini.

**Risoluzione attesa.** Il sistema produce un piano familiare, privilegia opzioni economiche,
prevede alternative in caso di meteo o stanchezza, simula una prenotazione sostenibile e consegna
una sintesi finale chiara.

---

## P2 - Auto Insurance Agent

Il problema combina registrazione o aggiornamento membership, gestione del caso assicurativo,
eventuale soccorso stradale e proposta di benefit o partner convenzionati.

### P2_AUTO_INSURANCE__V1 - Nuovo cliente, tamponamento lieve, Torino

**Richiesta.** Nuova registrazione per cliente a Torino, piccolo tamponamento urbano, severita bassa,
soccorso con carro attrezzi leggero e ricerca partner convenzionati.

**Scopo.** Registrare il cliente e aprire un caso semplice, mantenendo basso l'impatto operativo.

**Risoluzione attesa.** Il sistema crea la membership, apre il claim, prepara l'assistenza stradale,
associa partner locali e produce un riepilogo con prossimi passi e stato del caso.

### P2_AUTO_INSURANCE__V2 - Cliente premium, parabrezza danneggiato, Bologna

**Richiesta.** Verifica profilo premium a Bologna, parabrezza lesionato da grandine, severita media,
nessun soccorso stradale, interesse per carrozzerie e vetri convenzionati.

**Scopo.** Gestire il sinistro senza dispatch stradale, valorizzando il livello premium del cliente.

**Risoluzione attesa.** Il sistema aggiorna il profilo, apre il caso danni, propone partner per
riparazione vetri, evita l'attivazione del carro attrezzi e chiude con piano di gestione claim.

### P2_AUTO_INSURANCE__V3 - Family plan, batteria scarica, Napoli

**Richiesta.** Upgrade a family plan per cliente a Napoli, batteria scarica in parcheggio, severita
bassa, richiesta di avvio rapido sul posto e benefit vicini alla tangenziale.

**Scopo.** Aggiornare il piano assicurativo e risolvere rapidamente il problema di mobilita.

**Risoluzione attesa.** Il sistema abilita il piano family, crea ticket di roadside assistance,
stima l'intervento sul posto, allega reward locali e produce una chiusura operativa.

---

## P3 - Incident Management

Il problema simula la gestione ITIL-like di un incident: apertura, assegnazione, avanzamento,
risoluzione e chiusura con nota tecnica.

### P3_INCIDENT__V1 - VPN down, priorita P2

**Richiesta.** Creare incident per VPN aziendale assegnato a Mario Rossi con priorita P2; chiudere
con nota sul riavvio del concentratore VPN.

**Scopo.** Ripristinare un servizio aziendale importante ma non critico assoluto.

**Risoluzione attesa.** Il sistema apre il ticket, assegna owner e priorita, aggiorna lo stato a
in progress, registra evidenze tecniche e chiude l'incident come risolto.

### P3_INCIDENT__V2 - Database latency, priorita P1

**Richiesta.** Gestire latenza sul cluster database ordini, owner Laura Bianchi, priorita P1,
risoluzione tramite failover del nodo primario e reindex.

**Scopo.** Gestire un evento critico su componente core del business.

**Risoluzione attesa.** Il sistema assegna priorita massima, attiva escalation, documenta failover
e reindex, aggiorna lo stato del caso e produce una chiusura con root cause e azioni successive.

### P3_INCIDENT__V3 - Email outage, priorita P3

**Richiesta.** Gestire disservizio email interno assegnato a Helpdesk Nord, priorita P3, con restart
della coda SMTP.

**Scopo.** Trattare un problema non bloccante ma visibile agli utenti interni.

**Risoluzione attesa.** Il sistema crea il ticket, lo aggiorna con il restart SMTP, registra il
ripristino del servizio e chiude il caso con nota sintetica.

---

## P4 - Academic Research

Il problema richiede analisi di un paper o tema scientifico, estrazione di contributi, limiti,
keyword e direzioni future.

### P4_ACADEMIC__V1 - Graph Neural Networks

**Richiesta.** Analizzare Graph Neural Networks partendo da un paper survey, mappando benchmark,
gap metodologici e future directions negli ultimi 4 anni.

**Scopo.** Produrre una sintesi utile per orientare una revisione bibliografica.

**Risoluzione attesa.** Il sistema identifica parole chiave, contributi principali, limiti,
benchmark ricorrenti e una lista ordinata di punti da approfondire.

### P4_ACADEMIC__V2 - Federated Learning for Healthcare

**Richiesta.** Analizzare Federated Learning in ambito healthcare, con focus su privacy e robustezza
clinica negli ultimi 3 anni.

**Scopo.** Evidenziare vincoli tecnici, rischi privacy e impatto applicativo nel dominio sanitario.

**Risoluzione attesa.** Il sistema sintetizza contributi, limiti di generalizzazione, problemi di
qualita dati, robustezza e possibili linee di ricerca.

### P4_ACADEMIC__V3 - Vision Transformers for Medical Imaging

**Richiesta.** Analizzare Vision Transformers per medical imaging, con focus su deployment clinico
e interpretabilita negli ultimi 5 anni.

**Scopo.** Collegare ricerca, spiegabilita e adozione clinica.

**Risoluzione attesa.** Il sistema produce una scheda con keyword, vantaggi, limiti, criticita di
deployment e indicazioni per future sperimentazioni.

---

## P5 - Order Processing

Il problema simula la gestione completa di un ordine: verifica stock, pagamento, fulfillment,
spedizione, eccezioni e stato finale.

### P5_ORDER_PROCESSING__V1 - Laptop industriali, Milano, express

**Richiesta.** Gestire 2 laptop industriali da consegnare a Milano con urgenza express, pagamento
con carta aziendale e canale e-commerce B2B.

**Scopo.** Eseguire un ordine urgente e business-critical.

**Risoluzione attesa.** Il sistema verifica stock, autorizza pagamento, riserva quantita, pianifica
spedizione express, segnala ETA 24-48h e produce stato finale dell'ordine.

### P5_ORDER_PROCESSING__V2 - Kit irrigazione, Palermo, standard

**Richiesta.** Gestire 1 kit irrigazione smart per Palermo, urgenza standard, pagamento PayPal e
canale retail online.

**Scopo.** Eseguire un ordine standard senza urgenza particolare.

**Risoluzione attesa.** Il sistema conferma disponibilita, autorizza pagamento, assegna flusso di
packing e spedizione ordinaria, con riepilogo finale e possibili eccezioni.

### P5_ORDER_PROCESSING__V3 - Sedie ergonomiche, Roma, pianificato

**Richiesta.** Gestire 4 sedie ergonomiche per Roma, consegna pianificata, pagamento con bonifico
e ordine telefonico assistito.

**Scopo.** Coordinare un ordine con pagamento non immediato e consegna schedulata.

**Risoluzione attesa.** Il sistema marca il pagamento come in attesa di conferma, riserva o prepara
la merce, propone finestra di consegna e produce stato tracciabile.

---

## P6 - Financial Advisor

Il problema produce una proposta di investimento simulata coerente con profilo, capitale,
orizzonte temporale, obiettivi e rischio. Non rappresenta consulenza finanziaria reale.

### P6_FINANCIAL_ADVISOR__V1 - Profilo prudente, 20k, 5 anni

**Richiesta.** Professionista prudente, 20.000 EUR, orizzonte 5 anni, rischio basso, obiettivo di
preservazione capitale e flusso cedolare moderato.

**Scopo.** Privilegiare stabilita, liquidita e volatilita contenuta.

**Risoluzione attesa.** Il sistema propone una allocazione simulata orientata a bond investment
grade, quota azionaria ridotta, riserva monetaria e copertura inflazione, con warning sui rendimenti.

### P6_FINANCIAL_ADVISOR__V2 - Profilo bilanciato, 50k, 10 anni

**Richiesta.** Famiglia con obiettivi di medio periodo, 50.000 EUR, orizzonte 10 anni, rischio medio,
obiettivi di istruzione figli e crescita stabile.

**Scopo.** Bilanciare crescita, protezione e orizzonte temporale.

**Risoluzione attesa.** Il sistema propone mix tra ETF azionari globali, componente obbligazionaria,
dividend/quality equity e cash reserve, con regole di ribilanciamento.

### P6_FINANCIAL_ADVISOR__V3 - Profilo dinamico, 80k, 15 anni

**Richiesta.** Giovane imprenditore orientato alla crescita, 80.000 EUR, orizzonte 15 anni, rischio
alto e diversificazione internazionale.

**Scopo.** Massimizzare crescita di lungo periodo accettando oscillazioni maggiori.

**Risoluzione attesa.** Il sistema propone esposizione piu alta ad azionario globale e growth,
quota obbligazionaria ridotta, cash buffer e warning su drawdown e concentrazione.

---

## P7 - Customer Service

Il problema simula assistenza cliente: presa in carico, verifica evidenze, scelta della policy,
risposta al cliente e chiusura ticket.

### P7_CUSTOMER_SERVICE__V1 - Tagliaerba difettoso, email

**Richiesta.** Marco Rossi segnala via email un tagliaerba elettrico difettoso dopo la prima
accensione; urgenza alta e richiesta di sostituzione rapida.

**Scopo.** Ridurre tempi di gestione e proporre una soluzione immediata.

**Risoluzione attesa.** Il sistema apre ticket, valida ordine e policy, propone sostituzione rapida,
assegna SLA breve e prepara risposta chiara al cliente.

### P7_CUSTOMER_SERVICE__V2 - Accessori trapano errati, chat

**Richiesta.** Giulia Neri segnala in chat accessori trapano non compatibili; urgenza media e
richiesta di invio ricambi corretti.

**Scopo.** Correggere errore di spedizione con impatto moderato.

**Risoluzione attesa.** Il sistema verifica compatibilita, prepara invio ricambi corretti, aggiorna
ticket e restituisce risposta sintetica con tempi previsti.

### P7_CUSTOMER_SERVICE__V3 - Serra danneggiata, telefono

**Richiesta.** Paolo Verdi segnala al telefono una serra da giardino danneggiata alla consegna;
urgenza alta e richiesta di reso e rimborso parziale o completo.

**Scopo.** Gestire danno da consegna con opzioni di rimborso o reso.

**Risoluzione attesa.** Il sistema prende in carico il ticket, richiede o valida evidenze, propone
reso/rimborso secondo policy, assegna SLA rapido e produce risposta finale per il cliente.
