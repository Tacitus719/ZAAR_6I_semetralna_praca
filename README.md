# Miera civilného držania zbraní a spoločenská bezpečnosť v medzinárodnom porovnaní

Semestrálna práca z predmetu **Zber a analýza dát** (ZS 2026/2027)  
**Autor:** Bc. Marek Loj (STU MTF Trnava, I-PIAR komb.)

## Cieľ projektu
Kvantitatívne overenie tvrdenia *„predaj a držba zbraní civilistom zvyšuje spoločenskú bezpečnosť“* na vzorke krajín sveta ($N = 186$) pomocou otvorených medzinárodných databáz a exaktných štatistických testov v jazyku Python.

## Zdroje dát
- **Small Arms Survey (2018):** počet civilných zbraní na 100 obyvateľov
- **UNODC / Our World in Data (2013–2022):** miera úmyselných vrážd na 100 000 obyvateľov a podiel vrážd strelnou zbraňou (%)
- **World Bank (WDI):** Gini index (príjmová nerovnosť) a HDP na obyvateľa (USD)
- Agregovaný dataset: [Kaggle – Global Gun Violence & Civilian Firearms (2000–2024)](https://www.kaggle.com/datasets/dhananjayk2609/global-gun-violence-and-civilian-firearms/data)

## Štruktúra repozitára
- `01_inspect_data.py` – prieskum a kontrola úplnosti surových CSV súborov
- `02_analyze_hypotheses.py` – čistenie dát, Shapiro-Wilkov test normality, testovanie hypotéz H1–H5 a generovanie grafov
- `logs/` – surové textové výstupy (logy) zo spustenia skriptov
- `data/processed/analysis_dataset.csv` – výsledný spojený dataset použitý pri výpočtoch
- `outputs/figures/` – vygenerované grafy (Obr. 1 – Obr. 3)
- `docs/xloj_ZAAD_semestralna_praca_f.pdf` – kompletný text semestrálnej práce
- `docs/ZAAD_prezentacia_obhajoba.pptx` – prezentácia k obhajobe
- `docs/poznamky_k_obhajobe.md` – poznámky k obhajobe

## Súhrn výsledkov ($\alpha = 0{,}05$)

| Hypotéza | Testovaný vzťah ($N$) | Štatistický test | Výsledok | $p$-hodnota | Verdikt |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **H1** | Zbrane vs. celkové vraždy (186) | Spearmanova korelácia | $\rho = -0{,}0640$ | 0,3853 | Nezamietame $H_0$ |
| **H2** | Zbrane vs. % vrážd zbraňou (92) | Spearmanova korelácia | $\rho = +0{,}2740$ | 0,0082 | **Zamietame $H_0$** |
| **H3** | Top 25 % vs. Bottom 25 % (95) | Mann-Whitneyho U-test | $U = 974{,}5$ | 0,2548 | Nezamietame $H_0$ |
| **H4** | Zbrane + Gini + $\ln(\text{HDP})$ (136) | OLS regresia ($R^2 = 0{,}392$) | Gini $\beta = +0{,}550$, HDP $\beta = -0{,}214$, Zbr. $\beta = +0{,}095$ | $<0{,}001$ / $0{,}008$ / $0{,}217$ | **H4 potvrdená** |
| **H5** | Iba *High income* krajiny (80) | Spearmanova korelácia | $\rho = -0{,}0722$ | 0,5245 | Nezamietame $H_0$ |

## Replikácia výpočtov (Linux / macOS)

```bash
# 1. Vytvorenie a aktivácia virtuálneho prostredia
python3 -m venv guns_venv
source guns_venv/bin/activate

# 2. Inštalácia potrebných knižníc
pip install -r requirements.txt

# 3. Spustenie kontroly dát a kompletnej analýzy
python3 01_inspect_data.py > logs/01_inspect_data.log
python3 02_analyze_hypotheses.py > logs/02_analyze_hypotheses.log
