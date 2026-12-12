# Poznámky k obhajobe semestrálnej práce (ZAAD)

**Téma:** Miera civilného držania zbraní a spoločenská bezpečnosť v medzinárodnom porovnaní  
**Autor:** Bc. Marek Loj (STU MTF Trnava, I-PIAR komb., ZS 2026/2027)  
**Hlavné súbory:** `docs/xloj_ZAAD_semestralna_praca_f.pdf`, `02_analyze_hypotheses.py`, `logs/02_analyze_hypotheses.log`

---

## Celý príbeh práce v 3 vetách (na úvod prezentácie)

Overoval som tvrdenie, že *„predaj a držba zbraní civilistom zvyšuje bezpečnosť“*, na dátach zo **186 krajín sveta** (Small Arms Survey, UNODC, Svetová banka). Tvrdenie sa **nepotvrdilo** – viac zbraní neznižuje celkový počet vrážd, ale štatisticky významne zvyšuje podiel vrážd spáchaných strelnou zbraňou. Najsilnejším faktorom miery vrážd nie je počet zbraní, ale **príjmová nerovnosť (Gini index)** a **ekonomická úroveň (HDP na obyvateľa)**.

---

## Krok 1: Operacionalizácia a príprava dát

Ešte pred štatistikou bolo potrebné previesť abstraktné pojmy na merateľné indikátory (**operacionalizácia**):

| Skúmaný koncept | Indikátor (premenná) | Jednotka | Zdroj | Dostupnosť ($N$) |
| :--- | :--- | :--- | :--- | :---: |
| Ozbrojenosť civilistov | `firearms_per_100_people` *(proxy ukazovateľ)* | zbrane / 100 obyv. | Small Arms Survey (2018) | 216 |
| Bezpečnosť spoločnosti | `homicide_rate_clean` *(priemer 2013–2022)* | vraždy / 100 000 obyv. | UNODC / Our World in Data | 187 |
| Letalita strelných zbraní | `avg_2013_2022_firearm_share_of_homicides_pct` | % zo všetkých vrážd | UNODC | 92 |
| Príjmová nerovnosť | `gini_clean` *(r. 2017, pri chýbaní najnovší dostupný)* | index (0 – 100) | Svetová banka (WDI) | 136 |
| Ekonomická vyspelosť | `gdp_clean` *(r. 2017, pri chýbaní najnovší; $\ln(\text{HDP})$)* | USD / obyv. | Svetová banka (WDI) | 184 |

**Prečo práve takáto príprava dát (`02_analyze_hypotheses.py`):**
1. **Proxy ukazovateľ zbraní:** Celosvetová verejná databáza ročného maloobchodného predaja zbraní neexistuje, preto sa v odbornej praxi používa počet civilných zbraní na 100 obyvateľov.
2. **Prepojenie cez `ISO-3`:** Štandardizované trojpísmenové kódy krajín zaručujú presné spojenie tabuliek.
3. **10-ročný priemer vrážd (2013–2022):** Vyhladzuje náhodné ročné výkyvy v malých štátoch (kde aj 1–2 vraždy navyše výrazne skreslia ročnú mieru na 100 000 obyvateľov). Ak priemer chýbal, doplnil sa najnovší dostupný rok (`fillna`).
4. **Gini a HDP (prioritne r. 2017 + doplnenie z panelu):** Kvôli časovej konzistencii s dátami o zbraniach (2017) sa prioritne berie údaj z r. 2017 a pri chýbajúcich hodnotách sa dopĺňa najnovší dostupný rok z panelových dát (`fillna`), čím sa maximalizovala vzorka pre regresný model ($N = 136$).

**Reliabilita vs. Validita:**
* **Reliabilita (spoľahlivosť):** Oficiálne medzinárodné databázy + plne skriptovaný, replikovateľný postup v Pythone (rovnaký kód = rovnaké výsledky).
* **Validita (platnosť):** Úmyselné vraždy majú najvyššiu medzinárodnú validitu zo všetkých ukazovateľov kriminality, pretože miera nehlásených prípadov (*latencia*) je minimálna. Limity: odhad civilných zbraní zahŕňa aj neregistrované zbrane a bezpečnosť nezahŕňa len vraždy (nie majetkovú kriminalitu či samovraždy).

---

## Krok 2: Test normality – prečo práve tieto štatistické testy?

**Metóda: Shapiro-Wilkov test normality**
* **Na čo slúži:** Overuje, či majú dáta normálne (Gaussovo) rozdelenie. Od toho závisí voľba medzi parametrickými (Pearson, t-test) a neparametrickými testami.
* **Nulová hypotéza $H_0$:** Dáta pochádzajú z normálneho rozdelenia. Ak $p < 0{,}05$, normalitu zamietame.
* **Výsledok:** Pri všetkých 6 premenných vyšlo $p < 0{,}05$ (napr. zbrane $p = 2{,}61 \times 10^{-20}$, vraždy $p = 3{,}67 \times 10^{-19}$).
* **Prečo nie sú normálne:** Dáta majú silnú **pravostrannú šikmosť** – priemer je výrazne vyšší než medián:
  * Zbrane: priemer `9,67` vs. medián `5,35` (ťahajú to USA so `120,5`).
  * Vraždy: priemer `7,29` vs. medián `3,11` (ťahajú to štáty Latinskej Ameriky a Karibiku).
  * HDP: priemer `19 793,74 USD` vs. medián `8 106,34 USD`.
* **Metodologický dôsledok:** Použil som **neparametrické testy** (Spearmanova korelácia, Mann-Whitneyho U-test) a v regresnom modeli **logaritmickú transformáciu**.

---

## Krok 3: Pravidlo rozhodovania pri testovaní hypotéz ($\alpha = 0{,}05$)

* **Hladina významnosti $\alpha = 0{,}05$:** Akceptujeme max. 5 % riziko chyby I. druhu (že náhodný jav mylne vyhlásime za reálny vzťah).
* **$p < 0{,}05$** $\rightarrow$ **zamietame $H_0$** (vzťah alebo rozdiel je štatisticky významný).
* **$p \ge 0{,}05$** $\rightarrow$ **nezamietame $H_0$** *(nikdy nehovoriť „prijímame $H_0$“!)*.

---

## Krok 4: Prehľad použitých metód a výsledkov (H1 – H5)

### 1. Spearmanova poradová korelácia ($\rho$) – H1, H2, H5
* **Jednoduchý princíp:** Namiesto presných hodnôt zoradí krajiny do rebríčka (poradí) a porovnáva, či si poradia v oboch premenných zodpovedajú. Nevyžaduje normalitu a je odolná voči extrémnym hodnotám (*outliers*).
* **Škála $\rho$:** od $-1$ (dokonalá nepriama úmera) cez $0$ (žiadny vzťah) po $+1$ (dokonalá priama úmera).
* **Výsledky:**
  * **H1 – Zbrane vs. celkové vraždy ($N = 186$):** $\rho = -0{,}0640$, $p = 0{,}3853 \ge 0{,}05$ $\rightarrow$ **nezamietame $H_0$ (H1 zamietnutá)**. Na globálnej úrovni neexistuje štatisticky významný vzťah.
  * **H2 – Zbrane vs. % vrážd strelnou zbraňou ($N = 92$):** $\rho = +0{,}2740$, $p = 0{,}0082 < 0{,}05$ $\rightarrow$ **zamietame $H_0$ (H2 prijatá)**. Viac zbraní neznižuje počet vrážd, ale významne zvyšuje pravdepodobnosť, že vražda bude spáchaná strelnou zbraňou (*teória dostupnosti*).
  * **H5 – Len *High income* krajiny ($N = 80$):** $\rho = -0{,}0722$, $p = 0{,}5245 \ge 0{,}05$ $\rightarrow$ **nezamietame $H_0$**. Ani po izolácii ekonomicky vyspelých štátov sa nepotvrdilo, že by vyššia ozbrojenosť znižovala mieru vrážd.

### 2. Mann-Whitneyho U-test – H3
* **Jednoduchý princíp:** Neparametrická alternatíva dvojvýberového t-testu. Porovnáva **dve nezávislé skupiny** cez poradia a overuje, či majú rovnaké rozdelenie.
* **Skupiny:** Dolný kvartil ($\le 2{,}5$ zbraní / 100 obyv., $N = 48$, medián vrážd `2,83`) vs. Horný kvartil ($\ge 14{,}5$ zbraní / 100 obyv., $N = 47$, medián vrážd `1,28`).
* **Výsledok ($N = 95$):** $U = 974{,}5$, $p = 0{,}2548 \ge 0{,}05$ $\rightarrow$ **nezamietame $H_0$ (H3 zamietnutá)**. Zdanlivý rozdiel v mediánoch nie je štatisticky významný, pretože horný kvartil má obrovský rozptyl (od bezpečného Monaka `0,00` až po Americké Panenské ostrovy `49,86`).

### 3. Viacnásobná lineárna regresia (OLS) – H4
* **Jednoduchý princíp:** Na rozdiel od korelácie dá do jedného modelu **všetky 3 faktory súčasne** (Zbrane + Gini + HDP) a izoluje čistý vplyv každého faktora pri kontrole ostatných.
* **Prečo logaritmovanie:**
  * `log1p(vraždy)` = $\ln(1 + Y)$: zmierňuje šikmosť; `+1` je tam preto, lebo niektoré krajiny majú `0` vrážd a $\ln(0)$ nie je definovaný.
  * `log(HDP)`: zmierňuje šikmosť a zachytáva klesajúci hraničný prínos bohatstva.
* **Prečo Z-štandardizácia ($\beta$ koeficienty):** Premenné majú odlišné jednotky (zbrane/100 obyv., Gini body, USD). Prevodom na smerodajné odchýlky môžeme priamo porovnávať ich relatívnu silu podľa veľkosti $|\beta|$.
* **Výsledok ($N = 136$, $R^2 = 0{,}392$, upravené $R^2 = 0{,}378$):** Model vysvetľuje **39,2 %** variability miery vrážd.
  * **Gini index (nerovnosť):** $\beta = +0{,}5502$, $p = 1{,}73 \times 10^{-12}$ ($p < 0{,}001$) $\rightarrow$ **dominantný prediktor**.
  * **$\ln(\text{HDP na obyv.})$:** $\beta = -0{,}2138$, $p = 0{,}0078$ ($p < 0{,}01$) $\rightarrow$ **významný ochranný faktor**.
  * **Civilné zbrane / 100 obyv.:** $\beta = +0{,}0949$, $p = 0{,}2175$ $\rightarrow$ **štatisticky nevýznamné**.
  * **Verdikt:** **H4 prijatá.**

---

## Krok 5: Čo povedať k jednotlivým grafom

* **Obr. 1 (`01_zbrane_vs_vrazdy.png`):** Bodový graf v logaritmickej mierke (*symlog*). Ukazuje, že body netvoria klesajúcu čiaru (žiadne odstrašenie). Pekný kontrast vyspelých krajín: **USA** (120,5 zbraní; 5,4 vrážd) vs. **Švajčiarsko** (27,6; 0,6), **Slovensko** (6,5; 1,2) a takmer neozbrojené **Japonsko** (0,3; 0,3).
* **Obr. 2 (`02_kvartily_boxplot.png`):** Boxplot porovnávajúci 25 % najmenej a 25 % najviac ozbrojených krajín. Hoci medián vyzerá mierne nižší pri ozbrojenejších štátoch, krabice sa silno prekrývajú a horný kvartil siaha až k `49,9` (VIR) – preto $p = 0{,}255$ (nevýznamný rozdiel).
* **Obr. 3 (`03_regresia_beta.png`):** Horizontálny stĺpcový graf štandardizovaných $\beta$ koeficientov. Na prvý pohľad vidno dominanciu červeného stĺpca **Gini (+0,55)** oproti ochrannému zelenému **HDP (−0,21)** a drobnému, štatisticky nevýznamnému stĺpcu **Zbraní (+0,095)**.

---

## Krok 6: Metodologická reflexia (kľúčové pojmy z prednášky)

* **Systémový prístup (Syntéza):** Spoločenská bezpečnosť je komplexný systém; redukcionizmus (*„viac zbraní = viac bezpečia“*) neobstojí.
* **Humeov problém kauzality:** Prierezové dáta ukazujú asociáciu, nie príčinnosť. Môže existovať aj **reverzná kauzalita** (vysoká kriminalita vyvoláva dopyt po zbraniach).
* **Popperov kritický racionalizmus:** Vedecké hypotézy falzifikujeme dátami, nie dogmaticky dokazujeme.
* **Ekologický omyl:** Závery za celé štáty nemožno mechanicky prenášať na úroveň jednotlivca alebo domácnosti.

---

## Dôležité poznámky pod čiarou (na čo si dať pozor pri otázkach komisie)

1. **Prísne štatistická poznámka k H5:** Ak by sa komisia pýtala na formuláciu H5 (*„neexistuje vzťah“*), odpovedz: *„Viem, že nulovú hypotézu ($H_0$) nemožno definitívne dokázať, iba nezamietnuť; H5 bola zaradená ako kontrola robustnosti na podskupine vyspelých krajín, či sa efekt odstrašenia neprejaví aspoň tam – výsledok je v súlade s H5.“*
2. **Využitie nástroja AI (str. 16 v PDF):** Práca obsahuje transparentné vyhlásenie v súlade s *Opatrením rektora STU č. 1/2024* – AI asistent Antigravity slúžil ako podporný nástroj (Python skripty, korektúra, krížová verifikácia dát) a všetky výsledky boli nezávisle overené na primárnych dátach.
